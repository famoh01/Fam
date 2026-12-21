import os, sys, subprocess, zipfile, re
from pathlib import Path

OUT = Path('/tmp/out')
OUT.mkdir(parents=True, exist_ok=True)
CACHE = Path('/tmp/ws-cache')
CACHE.mkdir(parents=True, exist_ok=True)

def run(cmd, **kw):
    print('RUN:', ' '.join(str(x) for x in cmd)[:250], flush=True)
    return subprocess.run(cmd, **kw)

# 1. Download workspace parts 1 & 2 if not already present with expected sizes
targets = [
    ('1_caqYlRHOsTsae8W6Jv6ZmEVU8rMHMWg', CACHE / 'workspace_part1.zip', 74982406),
    ('1M2_XmPHd10xQbftXlbmmCFgeoN-1wNfo', CACHE / 'workspace_part2.zip', 74983653),
]
for fid, dest, expected in targets:
    if dest.exists() and dest.stat().st_size == expected:
        print('Cached OK:', dest, flush=True)
        continue
    if dest.exists():
        dest.unlink()
    r = run(['/tmp/venv/bin/gdown', f'https://drive.google.com/uc?id={fid}', '-O', str(dest)],
            capture_output=True, text=True)
    print('gdown rc=', r.returncode, 'stdout tail=', r.stdout[-500:], 'stderr tail=', r.stderr[-500:], flush=True)
    if not dest.exists() or dest.stat().st_size != expected:
        print(f'ERROR: {dest} missing or size mismatch (exists={dest.exists()}, size={dest.stat().st_size if dest.exists() else None}, expected={expected})', flush=True)

# 2. List all entries in workspace zips, and extract useful text/doc/script files
listing_lines = []
texts_zip_path = OUT / 'ws_texts.zip'
prio_kw = re.compile(r'(ep3|task|note|summary|todo|plan|prompt|readme|changelog|log|fix|pack|gen|item|drop|spec|mob|level|ore|stone|name|title|patch|build|merge)', re.I)
exts_text = {'.md', '.txt', '.py', '.sh', '.bat', '.ps1', '.json', '.ini', '.cfg', '.csv', '.xml', '.yaml', '.yml'}

total_uncomp = 0
MAX_UNCOMP = 38 * 1024 * 1024

with zipfile.ZipFile(texts_zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
    for fid, zpath, expected in targets:
        if not zipfile.is_zipfile(zpath):
            listing_lines.append(f'=== {zpath.name}: NOT A VALID ZIP (size={zpath.stat().st_size if zpath.exists() else "missing"}) ===')
            continue
        z = zipfile.ZipFile(zpath)
        infos = z.infolist()
        listing_lines.append(f'=== {zpath.name}: {len(infos)} entries ===')
        for info in infos:
            name = info.filename
            # decode possible utf-8 flag
            safe_name = name.encode('utf-8', 'replace').decode('utf-8')
            listing_lines.append(f'{info.file_size}\t{safe_name}')
        # Pick candidate files
        chosen = []
        for info in infos:
            if info.is_dir() or info.file_size == 0 or info.file_size > 1500000:
                continue
            n = info.filename
            nl = n.lower().replace('\\', '/')
            if '/.git/' in '/' + nl or nl.startswith('.git/'):
                continue
            if '/boost/' in nl or nl.startswith('boost/'):
                continue
            base = nl.rsplit('/', 1)[-1]
            ext = os.path.splitext(base)[1]
            score = 0
            if ext == '.md': score += 10
            if ext in exts_text: score += 3
            if '/' not in nl.strip('/'): score += 8  # root level files
            if prio_kw.search(base): score += 5
            if nl.startswith(('arena_notes', 'notes', 'docs', 'scripts', 'tools', 'ep3', 'output', 'out')) and ext in exts_text:
                score += 4
            if score >= 6 or (ext == '.py' and '/' not in nl.strip('/')):
                chosen.append((score, info))
        chosen.sort(key=lambda x: -x[0])
        for score, info in chosen:
            if total_uncomp >= MAX_UNCOMP:
                break
            try:
                data = z.read(info)
                if b'\x00\x00\x00\x00' in data[:64] and info.filename.lower().endswith(('.png', '.jpg', '.dll', '.exe')):
                    continue
                # avoid duplicates names
                arc = f'{zpath.stem}/{info.filename}'
                zout.writestr(arc, data)
                total_uncomp += len(data)
            except Exception as e:
                print('read err', info.filename, e, flush=True)

listing_lines.append(f'Extracted total_uncomp={total_uncomp} into {texts_zip_path} size={texts_zip_path.stat().st_size}')
(OUT / 'ws_zips_listing.txt').write_text('\n'.join(listing_lines), encoding='utf-8')
print('ws_texts.zip size:', texts_zip_path.stat().st_size, 'listing size:', (OUT / 'ws_zips_listing.txt').stat().st_size, flush=True)

# 3. Extract MiniA.exe from Ran Online.zip inside EP3.rar (cached) and scan strings
minia_cached = CACHE / 'MiniA.exe'
if not minia_cached.exists():
    ep3 = '/tmp/ep3-cache/EP3.rar'
    wout = Path('/tmp/ep3-work/outer')
    wout.mkdir(parents=True, exist_ok=True)
    r = run(['unrar', 'x', '-o+', ep3, str(wout) + '/', 'Ran/Ran Online.zip'], capture_output=True, text=True)
    print('unrar outer zip rc=', r.returncode, r.stderr[-500:], flush=True)
    zpath = wout / 'Ran' / 'Ran Online.zip'
    if zpath.exists():
        z = zipfile.ZipFile(zpath)
        names = z.namelist()
        mini_names = [n for n in names if n.lower() == 'minia.exe' or n.lower().endswith('/minia.exe')]
        print('MiniA candidates:', mini_names, flush=True)
        if mini_names:
            data = z.read(mini_names[0])
            minia_cached.write_bytes(data)
            # also save glogic.rcc and gameextext and servertext for reference
            OUT.joinpath('minia_names_found.txt').write_text('\n'.join(mini_names), encoding='utf-8')
    # Also extract CFG rar and cache unrar'd contents? Just save inner rar files to /tmp/ws-cache/inner
    r2 = run(['unrar', 'x', '-o+', ep3, str(wout) + '/', 'Ran/CFG DATABASE GLOGICSERVER.rar'], capture_output=True, text=True)
    print('unrar cfg rc=', r2.returncode, r2.stderr[-300:], flush=True)
    inner_dir = CACHE / 'inner'
    inner_dir.mkdir(parents=True, exist_ok=True)
    for p in wout.glob('Ran/*.rar'):
        (inner_dir / p.name).write_bytes(p.read_bytes())
    if zpath.exists():
        # don't copy 1.9GB into cache, just copy glogic.rcc from client zip to inner cache (already on local /tmp, but good on runner)
        pass

rep = []
if minia_cached.exists():
    b = minia_cached.read_bytes()
    rep.append(f'MiniA.exe size={len(b)}')
    # find occurrences of key ASCII strings and UTF-16LE strings with context offsets
    kws_ascii = [b'Ran Online', b'Harajuku', b'EP7', b'Ep7', b'1000lnw', b'rangameshop']
    for kw in kws_ascii:
        offs = [m.start() for m in re.finditer(re.escape(kw), b)]
        rep.append(f'ASCII {kw!r}: {len(offs)} hits -> offsets {offs[:30]}')
        for o in offs[:8]:
            seg = b[max(0, o-48):o+80]
            rep.append(f'   @{o}: {seg!r}')
    for kw in ['Ran Online', 'Harajuku', 'EP7', 'Ep7', '1000lnw', 'Omega']:
        pat = kw.encode('utf-16-le')
        offs = [m.start() for m in re.finditer(re.escape(pat), b)]
        rep.append(f'UTF16 {kw!r}: {len(offs)} hits -> offsets {offs[:30]}')
        for o in offs[:8]:
            sseg = b[max(0, o-16):o+120]
            rep.append(f'   @{o}: utf16 -> {sseg.decode("utf-16-le", errors="replace")!r} hex={sseg.hex()}')
    # Also check near 'Ran Online' exact null-terminated strings: count exact b'Ran Online\x00'
    exact = [m.start() for m in re.finditer(re.escape(b'Ran Online\x00'), b)]
    rep.append(f'Exact b"Ran Online\\x00" count={len(exact)} at {exact[:20]}')
    for o in exact:
        seg = b[max(0, o-32):o+64]
        rep.append(f'   exact @{o}: {seg!r} hex_after={b[o:o+64].hex(" ")}')

(OUT / 'minia_strings_report.txt').write_text('\n'.join(rep), encoding='utf-8')
print('Done job 5!', flush=True)
