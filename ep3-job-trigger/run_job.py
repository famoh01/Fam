import os, sys, re, zipfile
from pathlib import Path
import requests

OUT = Path('/tmp/out')
OUT.mkdir(parents=True, exist_ok=True)
CACHE = Path('/tmp/ws-cache')
CACHE.mkdir(parents=True, exist_ok=True)

def download_gdrive(fid, dest, expected_size):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size == expected_size:
        print(f'Already cached {dest.name} ({expected_size} B)', flush=True)
        return True
    if dest.exists():
        dest.unlink()
    s = requests.Session()
    s.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0'})
    urls = [
        f'https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t',
        f'https://drive.google.com/uc?export=download&id={fid}',
    ]
    for u in urls:
        try:
            print(f'Trying {u}', flush=True)
            r = s.get(u, stream=True, timeout=120)
            print('status:', r.status_code, 'headers:', dict(list(r.headers.items())[:10]), flush=True)
            ct = r.headers.get('Content-Type', '')
            if 'text/html' in ct.lower():
                # maybe confirmation form
                html = r.raw.read(200000).decode('utf-8', errors='replace')
                r.close()
                print('Got HTML, first 600 chars:', re.sub(r'\s+', ' ', html[:600]), flush=True)
                m_form = re.search(r'<form[^>]*action="([^"]+)"[^>]*>(.*?)</form>', html, re.S | re.I)
                if m_form:
                    action = m_form.group(1).replace('&amp;', '&')
                    params = dict(re.findall(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"', m_form.group(2)))
                    print('Found confirm form action:', action, 'params:', params, flush=True)
                    sep = '&' if '?' in action else '?'
                    q = '&'.join(f'{k}={v}' for k, v in params.items())
                    r = s.get(f'{action}?{q}', stream=True, timeout=180)
                    print('form follow status:', r.status_code, 'CT:', r.headers.get('Content-Type'), flush=True)
                    if r.status_code == 200 and 'text/html' not in r.headers.get('Content-Type', '').lower():
                        with open(dest, 'wb') as f:
                            for chunk in r.iter_content(chunk_size=1024*1024):
                                if chunk: f.write(chunk)
                        if dest.stat().st_size == expected_size:
                            print(f'Downloaded OK via form: {dest.stat().st_size} bytes', flush=True)
                            return True
                        print('Size mismatch after form:', dest.stat().st_size, flush=True)
                        if dest.exists(): dest.unlink()
                        continue
                continue
            if r.status_code != 200:
                r.close()
                continue
            with open(dest, 'wb') as f:
                for chunk in r.iter_content(chunk_size=1024*1024):
                    if chunk: f.write(chunk)
            print(f'Saved {dest} size={dest.stat().st_size}', flush=True)
            if dest.stat().st_size == expected_size and zipfile.is_zipfile(dest):
                return True
            if dest.exists(): dest.unlink()
        except Exception as e:
            print('Exc:', e, flush=True)
    return False

targets = [
    ('1_caqYlRHOsTsae8W6Jv6ZmEVU8rMHMWg', CACHE / 'workspace_part1.zip', 74982406),
    ('1M2_XmPHd10xQbftXlbmmCFgeoN-1wNfo', CACHE / 'workspace_part2.zip', 74983653),
]

for fid, dest, sz in targets:
    ok = download_gdrive(fid, dest, sz)
    print(f'Target {dest.name} ok={ok}', flush=True)

listing_lines = []
texts_zip_path = OUT / 'ws_texts.zip'
prio_kw = re.compile(r'(ep3|task|note|summary|todo|plan|prompt|readme|changelog|log|fix|pack|gen|item|drop|spec|mob|level|ore|stone|name|title|patch|build|merge|config)', re.I)
exts_text = {'.md', '.txt', '.py', '.sh', '.bat', '.ps1', '.json', '.ini', '.cfg', '.csv', '.yaml', '.yml'}

total_uncomp = 0
MAX_UNCOMP = 50 * 1024 * 1024

with zipfile.ZipFile(texts_zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
    seen_arc = set()
    for fid, zpath, expected in targets:
        if not zpath.exists() or not zipfile.is_zipfile(zpath):
            listing_lines.append(f'=== {zpath.name}: NOT A VALID ZIP (exists={zpath.exists()}, size={zpath.stat().st_size if zpath.exists() else None}) ===')
            continue
        z = zipfile.ZipFile(zpath)
        infos = z.infolist()
        listing_lines.append(f'=== {zpath.name}: {len(infos)} entries ===')
        for info in infos:
            listing_lines.append(f'{info.file_size}\t{info.filename}')
        chosen = []
        for info in infos:
            if info.is_dir() or info.file_size == 0 or info.file_size > 2000000:
                continue
            n = info.filename
            nl = n.lower().replace('\\', '/')
            if '.git/' in nl or nl.startswith('.git/') or '/boost/' in nl or nl.startswith('boost/'):
                continue
            base = nl.rsplit('/', 1)[-1]
            ext = os.path.splitext(base)[1]
            score = 0
            if ext == '.md': score += 15
            if ext in exts_text: score += 4
            if '/' not in nl.strip('/'): score += 10
            if prio_kw.search(base): score += 6
            if nl.startswith(('ep3', 'notes', 'docs', 'scripts', 'tools', 'output', 'out', 'patch')):
                if ext in exts_text or ext == '.py': score += 4
            if score >= 8:
                chosen.append((score, info))
        chosen.sort(key=lambda x: -x[0])
        print(f'{zpath.name}: chosen {len(chosen)} text files to pack', flush=True)
        for score, info in chosen:
            if total_uncomp >= MAX_UNCOMP:
                break
            try:
                data = z.read(info)
                arc = f'{zpath.stem}/{info.filename}'
                if arc in seen_arc: continue
                seen_arc.add(arc)
                zout.writestr(arc, data)
                total_uncomp += len(data)
            except Exception as e:
                print('read err', info.filename, e, flush=True)

listing_lines.append(f'Extracted total_uncomp={total_uncomp} into {texts_zip_path} size={texts_zip_path.stat().st_size}')
(OUT / 'ws_zips_listing.txt').write_text('\n'.join(listing_lines), encoding='utf-8')
print('ws_texts.zip size:', texts_zip_path.stat().st_size, 'listing size:', (OUT / 'ws_zips_listing.txt').stat().st_size, flush=True)
