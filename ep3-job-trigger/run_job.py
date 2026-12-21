import os, subprocess, zipfile, collections, gzip, shutil

OUT = '/tmp/out'
os.makedirs(OUT, exist_ok=True)
EP3 = '/tmp/ep3-cache/EP3.rar'

def run(cmd):
    print('+', ' '.join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True)
    print('rc=', r.returncode, flush=True)
    if r.returncode != 0:
        print('stderr:', r.stderr.decode('utf-8', 'replace')[-2000:], flush=True)
    return r

def maybe_gz(path, thresh=2_000_000):
    sz = os.path.getsize(path)
    if sz > thresh:
        gz = path + '.gz'
        with open(path, 'rb') as f, gzip.open(gz, 'wb') as g:
            g.write(f.read())
        os.remove(path)
        print(f'gzipped {path}: {sz} -> {os.path.getsize(gz)}', flush=True)

outer_dir = '/tmp/ep3-work/outer'
os.makedirs(outer_dir, exist_ok=True)
r = run(['unrar', 'x', '-o+', EP3, outer_dir + '/'])
open(os.path.join(OUT, 'outer_extract.log'), 'wb').write(r.stdout[-200000:] + b'\n' + r.stderr)

ran_dir = os.path.join(outer_dir, 'Ran')
if not os.path.isdir(ran_dir):
    ran_dir = outer_dir
    for root, dirs, files in os.walk(outer_dir):
        if any('Ran Online.zip' == fn or fn.endswith('.rar') for fn in files):
            ran_dir = root
            break
print('ran_dir =', ran_dir, 'contents:', os.listdir(ran_dir), flush=True)

for fn in os.listdir(ran_dir):
    if fn.endswith('sql.txt'):
        shutil.copy(os.path.join(ran_dir, fn), os.path.join(OUT, 'sql_clean.txt'))

def zip_decode_name(info):
    raw_name = info.filename
    if info.flag_bits & 0x800:
        return raw_name
    try:
        b = raw_name.encode('cp437')
        try:
            return b.decode('utf-8')
        except UnicodeDecodeError:
            try:
                return b.decode('cp874')
            except Exception:
                return b.decode('cp1252', 'replace')
    except Exception:
        return raw_name

def list_zip(zpath, base_name):
    z = zipfile.ZipFile(zpath)
    infos = z.infolist()
    lines = []
    top = collections.defaultdict(lambda: [0, 0])
    ext = collections.Counter()
    for inf in infos:
        name = zip_decode_name(inf)
        lines.append(f"{inf.file_size}\t{inf.compress_size}\t{name}")
        parts = name.replace('\\', '/').strip('/').split('/')
        t = parts[0] if len(parts) <= 2 else '/'.join(parts[:2])
        top[t][0] += 1
        top[t][1] += inf.file_size
        e = os.path.splitext(name)[1].lower()
        ext[e] += 1
    with open(os.path.join(OUT, base_name + '_paths.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    maybe_gz(os.path.join(OUT, base_name + '_paths.txt'))
    with open(os.path.join(OUT, base_name + '_summary.txt'), 'w', encoding='utf-8') as f:
        f.write(f'Entries: {len(infos)}\nTotal uncompressed: {sum(i.file_size for i in infos):,}\n\nTop folders:\n')
        for k, (cnt, sz) in sorted(top.items(), key=lambda x: -x[1][1]):
            f.write(f'{sz:15,d}  {cnt:7d} files  {k}\n')
        f.write('\nExtensions:\n')
        for e, c in ext.most_common(80):
            f.write(f'{e or "(none)"}: {c}\n')

small_rars = []
for fn in sorted(os.listdir(ran_dir)):
    fp = os.path.join(ran_dir, fn)
    if fn.lower().endswith('.rar') and os.path.isfile(fp) and os.path.getsize(fp) < 100_000_000:
        small_rars.append((fn, fp))
    elif fn.lower().endswith('.zip'):
        list_zip(fp, fn.replace('.zip', ''))

manifest_lines = []
text_exts = {'.txt', '.ini', '.cfg', '.conf', '.sql', '.xml', '.json', '.csv', '.bat', '.cmd', '.php', '.asp', '.aspx', '.htm', '.html', '.js', '.lua', '.reg', '.inf', '.md', '.list', '.log'}

for idx, (fn, fp) in enumerate(small_rars):
    tag = f'rar{idx}'
    lres = run(['unrar', 'l', fp])
    open(os.path.join(OUT, f'{tag}_listing.txt'), 'wb').write(lres.stdout)
    dest = f'/tmp/ep3-work/{tag}'
    os.makedirs(dest, exist_ok=True)
    run(['unrar', 'x', '-o+', fp, dest + '/'])
    manifest_lines.append(f'=== {tag}: {fn} ===')
    for root, dirs, files in os.walk(dest):
        for name in sorted(files):
            full = os.path.join(root, name)
            rel = os.path.relpath(full, dest)
            sz = os.path.getsize(full)
            manifest_lines.append(f'{sz:12d}  {tag}/{rel}')
            e = os.path.splitext(name)[1].lower()
            if sz < 5_000_000 and (e in text_exts or e == ''):
                outpath = os.path.join(OUT, 'inner_files', tag, rel)
                os.makedirs(os.path.dirname(outpath), exist_ok=True)
                shutil.copy(full, outpath)

open(os.path.join(OUT, 'inner_manifest.txt'), 'w', encoding='utf-8').write('\n'.join(manifest_lines) + '\n')
print('DONE JOB2', flush=True)
