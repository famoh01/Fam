import os, subprocess, zipfile, shutil, re, pathlib

OUT = '/tmp/out'
os.makedirs(OUT, exist_ok=True)
EP3 = '/tmp/ep3-cache/EP3.rar'

def run(cmd):
    print('+', ' '.join(str(c) for c in cmd), flush=True)
    r = subprocess.run(cmd, capture_output=True)
    print('rc=', r.returncode, flush=True)
    if r.returncode != 0:
        print('stderr:', r.stderr.decode('utf-8', 'replace')[-1500:], flush=True)
    return r

# 1. Extract outer small files (inner rars except Ran Online.zip and เครื่องมือ.zip)
outer_dir = '/tmp/ep3-work/outer'
os.makedirs(outer_dir, exist_ok=True)
run(['unrar', 'x', '-o+', EP3, outer_dir + '/',
     'Ran/CFG DATABASE GLOGICSERVER.rar',
     'Ran/GMC EP11 ใช้ตัวนี้.rar',
     'Ran/patch.rar',
     'Ran/ล้างข้อมูล sql.txt'])
ran_dir = os.path.join(outer_dir, 'Ran')
if not os.path.isdir(ran_dir):
    ran_dir = outer_dir

# extract inner CFG rar
cfg_dest = '/tmp/ep3-work/cfg'
os.makedirs(cfg_dest, exist_ok=True)
for fn in os.listdir(ran_dir):
    if fn.startswith('CFG DATABASE') and fn.endswith('.rar'):
        run(['unrar', 'x', '-o+', os.path.join(ran_dir, fn), cfg_dest + '/'])

# copy both glogicserver.rcc and RanGame1.bak from CFG
for root, dirs, files in os.walk(cfg_dest):
    for name in files:
        full = os.path.join(root, name)
        if name.lower() == 'glogicserver.rcc':
            shutil.copy(full, os.path.join(OUT, 'glogicserver_from_cfg.rcc'))
        if name.lower() == 'rangame1.bak':
            shutil.copy(full, os.path.join(OUT, 'RanGame1_from_cfg.bak'))

# 2. From outer EP3.rar, extract Database ล่าสุด sql2008r2.rar too so we can get latest RanGame1.bak
os.makedirs('/tmp/ep3-work/dbz', exist_ok=True)
for fn in os.listdir(ran_dir):
    if fn.startswith('Database') and fn.endswith('.rar'):
        dbdest = '/tmp/ep3-work/dbz'
        run(['unrar', 'x', '-o+', os.path.join(ran_dir, fn), dbdest + '/'])
        for root, dirs, files in os.walk(dbdest):
            for name in files:
                if name.lower() == 'rangame1.bak':
                    shutil.copy(os.path.join(root, name), os.path.join(OUT, 'RanGame1_from_latestdb.bak'))

# 3. Extract targeted entries from Ran/Ran Online.zip (need extract from outer RAR first? No - Ran Online.zip is inside outer RAR!)
# Check if Ran Online.zip is already on disk; if not extract it from outer RAR
ron_zip_path = None
for root, dirs, files in os.walk(outer_dir):
    for fn in files:
        if fn.endswith('.zip') and fn.startswith('Ran Online'):
            ron_zip_path = os.path.join(root, fn)
if not ron_zip_path:
    # find member path
    lres = run(['unrar', 'lb', EP3])
    member = None
    for line in lres.stdout.decode('utf-8', 'replace').splitlines():
        if line.strip().endswith('Ran Online.zip'):
            member = line.strip()
            break
    print('Extracting Ran Online.zip member:', member, flush=True)
    if member:
        run(['unrar', 'x', '-o+', EP3, member, outer_dir + '/'])
        cand = os.path.join(outer_dir, member)
        if os.path.exists(cand):
            ron_zip_path = cand
        else:
            for root, dirs, files in os.walk(outer_dir):
                for fn in files:
                    if fn == 'Ran Online.zip':
                        ron_zip_path = os.path.join(root, fn)

print('ron_zip_path =', ron_zip_path, flush=True)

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
                return raw_name
    except Exception:
        return raw_name

if ron_zip_path:
    z = zipfile.ZipFile(ron_zip_path)
    for info in z.infolist():
        name = zip_decode_name(info).replace('\\', '/')
        low = name.lower()
        want = (
            low.startswith('data/glogic/') or
            low.startswith('data/glogicserver/') or
            low.startswith('data/gui/') or
            ('/' not in low.strip('/') and low.endswith(('.ini', '.bat', '.txt', '.bin')))
        )
        if want and not info.is_dir():
            data = z.read(info)
            outp = os.path.join(OUT, 'client_data', name)
            os.makedirs(os.path.dirname(outp), exist_ok=True)
            with open(outp, 'wb') as f:
                f.write(data)
    # also copy MiniA.exe? no, keep small for now

# 4. Extract source zip from outer (61.5MB compressed) - extract it then pick source files
src_zip_path = None
lres = run(['unrar', 'lb', EP3])
for line in lres.stdout.decode('utf-8', 'replace').splitlines():
    if line.strip().endswith('.zip') and 'Ran Online' not in line and not line.strip().endswith('.'):
        print('zip member:', line.strip(), flush=True)
        if line.strip().endswith('.zip') and 'Ran Online.zip' not in line:
            run(['unrar', 'x', '-o+', EP3, line.strip(), outer_dir + '/'])
            cand = os.path.join(outer_dir, line.strip())
            if os.path.exists(cand):
                src_zip_path = cand

print('src_zip_path =', src_zip_path, flush=True)
if src_zip_path and os.path.exists(src_zip_path):
    z = zipfile.ZipFile(src_zip_path)
    keep_prefixes = ('fieldserver/', 'agentserver/', 'loginserver/', 'sessionserver/', 'cryptionrcc/', 'emulator/', 'basic/', 'netserverlib/', 'ranmanager/')
    keywords = ('drop', 'itemedit', 'mobnpcedit')
    src_count = 0
    for info in z.infolist():
        name = zip_decode_name(info).replace('\\', '/')
        low = name.lower()
        if info.is_dir(): continue
        e = os.path.splitext(name)[1].lower()
        if e not in ('.cpp', '.h', '.c', '.inl', '.txt', '.ini', '.rc', '.bat', '.md'):
            continue
        if any(low.startswith(p) for p in keep_prefixes) or any(k in low for k in keywords):
            if 'boost' in low or '/debug/' in low or '/release' in low: continue
            if info.file_size > 2_000_000: continue
            outp = os.path.join(OUT, 'src', name)
            os.makedirs(os.path.dirname(outp), exist_ok=True)
            with open(outp, 'wb') as f:
                f.write(z.read(info))
            src_count += 1
    print('source files saved:', src_count, flush=True)

# 5. Search .bak files for table/procedure strings relating to Drop/Item/Server
def extract_strings(b, minlen=4):
    res = []
    # ascii
    for m in re.finditer(rb'[\x20-\x7e]{%d,}' % minlen, b):
        res.append(m.group(0).decode('ascii'))
    # utf-16le ascii-range
    for m in re.finditer(rb'(?:[\x20-\x7e]\x00){%d,}' % minlen, b):
        res.append(m.group(0).decode('utf-16le'))
    return res

for tag in ('RanGame1_from_cfg.bak', 'RanGame1_from_latestdb.bak'):
    p = os.path.join(OUT, tag)
    if os.path.exists(p):
        b = open(p, 'rb').read()
        strs = extract_strings(b)
        # table definitions & drop mentions
        interesting = set()
        for s in strs:
            if re.search(r'drop|item|server|monster|service_provider|server_name', s, re.I):
                interesting.add(s[:300])
        with open(os.path.join(OUT, tag + '.strings.txt'), 'w', encoding='utf-8') as f:
            for s in sorted(interesting)[:20000]:
                f.write(s + '\n')
        print(tag, 'matched strings:', len(interesting), flush=True)

print('DONE JOB3', flush=True)
