import os, subprocess, zipfile

OUT = '/tmp/out'
os.makedirs(OUT, exist_ok=True)
EP3 = '/tmp/ep3-cache/EP3.rar'
outer_dir = '/tmp/ep3-work/outer'
os.makedirs(outer_dir, exist_ok=True)

r = subprocess.run(['unrar', 'x', '-o+', EP3, outer_dir + '/', 'Ran/ซอสโคด.zip'], capture_output=True)
print('unrar rc', r.returncode, r.stderr.decode('utf-8', 'replace')[-1000:], flush=True)

src_zip = os.path.join(outer_dir, 'Ran/ซอสโคด.zip')
assert os.path.exists(src_zip), f'not found {src_zip}'

z = zipfile.ZipFile(src_zip)
outzip = zipfile.ZipFile(os.path.join(OUT, 'src_all.zip'), 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9)

skip_dirs = ('=boost/', 'netclientlib/boost/', '=dx_include/', '=dx_lib/', '=tbblib/', '=vorbislib/', '=include/', '=library/', '=redist/', '=dll/')
cnt = 0
tot = 0
for info in z.infolist():
    name = info.filename
    # decode thai names if mojibake
    if not (info.flag_bits & 0x800):
        try:
            b = name.encode('cp437')
            try: name = b.decode('utf-8')
            except Exception:
                try: name = b.decode('cp874')
                except Exception: pass
        except Exception: pass
    low = name.lower()
    if info.is_dir(): continue
    if low.startswith(skip_dirs) or '/boost/' in low or 'boost/' in low[:30]: continue
    e = os.path.splitext(name)[1].lower()
    if e not in ('.cpp', '.h', '.c', '.inl'): continue
    if '/release' in low or '/debug' in low or '_builddata' in low or 'release' in low.split('/')[-2]:
        # skip compiled intermediate .cpp? only skip obvious build dirs (ReleaseD_Read etc.)
        if any(x in low for x in ('/released_read/', '/release/', '/debug/')):
            continue
    data = z.read(info)
    outzip.writestr(name, data)
    cnt += 1
    tot += len(data)
outzip.close()
print(f'Packed {cnt} files, uncompressed {tot} bytes, zip size {os.path.getsize(os.path.join(OUT, "src_all.zip"))}', flush=True)
