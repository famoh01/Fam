# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
EP3-style patch builder for EP3.rar (Ran Online, ran-1000lnw build).
Self-contained core: reads client files (bytes) and returns patched files + stats + Thai README.
"""
import io
import os
import re
import sys
import subprocess
import copy
import struct
import zipfile
import hashlib
from collections import Counter, defaultdict

try:
    from Crypto.Cipher import AES
except ImportError:
    import subprocess
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pycryptodome'], check=True)
    from Crypto.Cipher import AES

# ------------------------- Crypto (verified byte-identical roundtrips) -------------------------
ENC_T = bytes([205,240,162,226,237,136,227,152,188,102,193,124,244,219,71,150,246,108,94,17,175,47,64,66,65,7,222,76,138,99,77,81,192,155,56,39,25,3,151,101,61,68,172,167,24,160,97,19,179,180,198,33,21,224,197,15,120,196,239,44,83,38,46,103,84,95,213,200,170,23,70,149,163,148,251,186,211,189,100,42,191,52,72,53,67,215,245,207,144,146,45,181,93,147,153,80,116,114,49,4,88,16,90,127,255,202,85,55,178,221,229,10,13,105,177,58,0,60,234,34,50,141,242,156,134,28,176,118,48,1,210,6,187,119,243,128,232,166,5,236,137,73,253,217,214,212,69,111,79,184,51,87,216,135,168,158,249,92,35,182,107,235,126,31,2,254,133,233,18,201,174,8,159,82,37,113,9,63,41,104,59,26,231,145,89,122,110,142,86,164,29,30,169,154,223,112,140,78,75,220,238,54,143,195,131,130,228,139,121,109,12,161,125,57,74,190,250,171,209,199,40,123,204,247,183,173,98,185,208,248,241,14,27,203,218,230,43,96,22,194,129,11,115,165,32,132,91,36,157,117,225,206,20,106,62,252])
DEC_T = bytes([116,129,164,37,99,138,131,25,171,176,111,241,210,112,231,55,101,19,168,47,252,52,238,69,44,36,181,232,125,190,191,163,244,51,119,158,247,174,61,35,220,178,79,236,59,90,62,21,128,98,120,150,81,83,201,107,34,213,115,180,117,40,254,177,22,24,23,84,41,146,70,14,82,141,214,198,27,30,197,148,95,31,173,60,64,106,188,151,100,184,102,246,157,92,18,65,237,46,226,29,78,39,9,63,179,113,253,160,17,209,186,147,195,175,97,242,96,249,127,133,56,208,185,221,11,212,162,103,135,240,205,204,245,166,124,153,5,140,28,207,196,121,187,202,88,183,89,93,73,71,15,38,7,94,193,33,123,248,155,172,45,211,2,72,189,243,137,43,154,192,68,217,42,225,170,20,126,114,108,48,49,91,159,224,149,227,75,132,8,77,215,80,32,10,239,203,57,54,50,219,67,169,105,233,222,0,251,87,228,218,130,76,145,66,144,85,152,143,234,13,199,109,26,194,53,250,3,6,206,110,235,182,136,167,118,161,139,4,200,58,1,230,122,134,12,86,16,223,229,156,216,74,255,142,165,104])
assert len(ENC_T) == 256 and len(DEC_T) == 256

KEYS = [
    "fjiw239rnisf9342",
    "0in123joydn11ps9",
    "skrkrhtlvdj!@#wpfrmfjgrpgo!@#$qk",
    "Ball!naja@rREffewf$#!1fe@#$32a4@kk",
    "32165479@#!$!@EWCXCXZDASDFIO*#@",
]
KL = [16, 16, 32, 32, 32]

def get_key(v):
    assert 1 <= v <= 5, v
    return KEYS[v - 1].encode('latin1').ljust(KL[v - 1], b'\x00')[:KL[v - 1]]

def ccrypt_dec(b):
    return bytes((((x - 0x63) & 0xff) ^ 0x03) for x in b)

def ccrypt_enc(b):
    return bytes((((x ^ 0x03) + 0x63) & 0xff) for x in b)

def dec_rcc_text(raw):
    d = ccrypt_dec(raw)
    v = struct.unpack_from('<I', d, 0)[0]
    assert 1 <= v <= 5, v
    ct = d[4:4 + ((len(d) - 4) // 16 * 16)]
    plain = AES.new(get_key(v), AES.MODE_ECB).decrypt(ct)
    return v, plain

def enc_rcc(plain, ver):
    pad = (-len(plain)) % 16
    return ccrypt_enc(struct.pack('<I', ver) + AES.new(get_key(ver), AES.MODE_ECB).encrypt(plain + b'\x00' * pad))

def dec_param(raw):
    v = struct.unpack_from('<I', raw, 0)[0]
    ct = raw[4:4 + ((len(raw) - 4) // 16 * 16)]
    return v, AES.new(get_key(v), AES.MODE_ECB).decrypt(ct)

def enc_param(plain, ver):
    pad = (-len(plain)) % 16
    return struct.pack('<I', ver) + AES.new(get_key(ver), AES.MODE_ECB).encrypt(plain + b'\x00' * pad)

def patch_param_title_bytes(raw, new_title=b'Ran Online EP3'):
    v, plain = dec_param(raw)
    # Only touch the Title= assignment; preserve everything before it byte-for-byte.
    m = re.search(rb'(?m)^[ \t]*Title[ \t]*=[^=\r\n\x00]*', plain)
    assert m, 'Title key not found in param.ini'
    new_plain = plain[:m.start()] + b'Title= ' + new_title + b'\r\n'
    new_raw = enc_param(new_plain, v)
    # Verify byte-identical roundtrip with our own encoder
    assert dec_param(new_raw)[1] == new_plain + b'\x00' * ((-len(new_plain)) % 16)
    v2, chk = dec_param(new_raw)
    assert v2 == v and chk == new_plain + b'\x00' * ((-len(new_plain)) % 16)
    assert chk.startswith(plain[:m.start()]), 'prefix before Title changed!'
    return new_raw

# ------------------------- gltexfile faithful parser -------------------------
GEN_SEPS = frozenset([9, 32, 44, 123, 125, 91, 93, 40, 41, 124])  # \t ' ' , { } [ ] ( ) |
CS_SEPS = frozenset([9, 32, 44, 91, 93])                           # \t ' ' , [ ]

def gltex_lines(bstr):
    # CBaseString::GetNextLine lines (CR/LF), each treated as NUL-terminated C string
    for line in re.split(rb'\r\n|\r|\n', bstr):
        nul = line.find(b'\x00')
        if nul != -1:
            line = line[:nul]
        yield line

def gltex_split_line(line, seps):
    toks = []
    cur = bytearray()
    i = 0
    L = len(line)
    while i < L:
        c = line[i]
        if c >= 0x81:  # DBCS lead byte (gltexfile DoSeparate CHARSet::IsLeadChar)
            cur.append(c)
            if i + 1 < L:
                cur.append(line[i + 1])
            i += 2
            continue
        if c not in seps:
            cur.append(c)
            i += 1
            continue
        i += 1
        if cur:
            toks.append(bytes(cur))
            cur = bytearray()
    if cur:
        toks.append(bytes(cur))
    final = []
    for t in toks:
        idx = t.find(b'//')
        if idx == 0:
            break
        elif idx != -1:
            final.append(t[:idx])
            break
        final.append(t)
    return final

def gen_toks(line):
    return gltex_split_line(line, GEN_SEPS)

def cs_toks(line):
    return gltex_split_line(line, CS_SEPS)

def cs_item_pos(t):
    # Returns (mid, sid, has_pos) for a cInventory row vector (including flag at t[0])
    dp = len(t)
    if not t or t[0] != b'cInventory' or dp < 3:
        return None
    try:
        if dp in (11, 12):
            return int(t[1]), int(t[2]), False
        elif dp in (13, 14, 21, 22):
            return int(t[3]), int(t[4]), True
    except ValueError:
        return None
    return None

def parse_cs_cinv_rows(p):
    """Return list of active cInventory token-lists that gltexfile::getflagnum('cInventory') would see."""
    out = []
    for ln in gltex_lines(p):
        t = cs_toks(ln)
        if t and t[0] == b'cInventory':
            out.append(t)
    return out

# ------------------------- item.isf parser & editor -------------------------
ITEM_NAME = {}

def parse_isf_records(body):
    u32 = lambda o: struct.unpack_from('<I', body, o)[0]
    n = u32(0)
    assert 10000 < n < 20000, n
    pos = 4
    items = []
    for idx in range(n):
        pos += 4  # iver (u32)
        rec = {'mid': 0, 'sid': 0, 'emtype': None, 'rcc': 0, 'rldw': 0, 'rlup': 0, 'spec': 0, 't6_offs': []}
        while True:
            t = u32(pos)
            pos += 4
            if t == 0xEDEDEDED:
                break
            if t == 10:
                pos += 64  # SRANDOM_OPT fixed 64 bytes, no dwSize
                continue
            sz = u32(pos + 4)
            b0 = pos + 8
            if t == 1 and sz >= 54:
                nid = u32(b0)
                rec['mid'] = nid & 0xffff
                rec['sid'] = nid >> 16
                sl = u32(b0 + 8)
                p = b0 + 12 + sl
                rec['emtype'] = u32(p + 34)
                rec['rcc'] = u32(p + 42)
                rec['rldw'] = struct.unpack_from('<H', body, p + 50)[0]
                rec['rlup'] = struct.unpack_from('<H', body, p + 52)[0]
            elif t == 6 and sz >= 4:
                rec['spec'] = u32(b0)
                rec['t6_offs'].append(b0)
            pos = b0 + sz
        items.append(rec)
    assert pos == len(body), ('isf walk mismatch', pos, len(body))
    return items

# ------------------------- Crow / .genitem item sources for closure check -------------------------
def walk_crows(crow_mnsf_raw):
    mraw = ccrypt_dec(crow_mnsf_raw)
    assert mraw[:6] == b'GLCROW', mraw[:6]
    cbody = mraw[132:].translate(DEC_T)
    u32 = lambda o: struct.unpack_from('<I', cbody, o)[0]
    numcrow = u32(4)
    pos = 8
    mob_gen = set()
    mob_qt = set()
    direct = set()
    for ci in range(numcrow):
        pos += 4
        cg = ''
        cqt = ''
        while True:
            t = u32(pos)
            pos += 4
            if t == 0xEDEDEDED:
                break
            ds = u32(pos + 4)
            pos += 8
            b0 = pos
            if t == 3:
                gid = u32(b0 + 4)
                wgir = struct.unpack_from('<H', cbody, b0 + 10)[0]
                if wgir > 0 and (gid & 0xffff) not in (0, 65535):
                    direct.add((gid & 0xffff, gid >> 16))
                sl1 = u32(b0 + 12)
                s1 = bytes(cbody[b0 + 16:b0 + 16 + sl1]).split(b'\x00')[0].decode('cp874', errors='replace')
                p2 = b0 + 16 + sl1
                sl2 = u32(p2)
                s2 = bytes(cbody[p2 + 4:p2 + 4 + sl2]).split(b'\x00')[0].decode('cp874', errors='replace')
                cg, cqt = s1, s2
                pos = p2 + 4 + sl2
                continue
            pos = b0 + ds
        for g in cg.split(';'):
            g = g.strip()
            if g and g != '0':
                mob_gen.add(g.lower())
        for q in cqt.split(';'):
            q = q.strip()
            if q and q != '0':
                mob_qt.add(q.lower())
    return numcrow, mob_gen, mob_qt, direct

def parse_boxes(body, item_mids):
    u32 = lambda o: struct.unpack_from('<I', body, o)[0]
    n = u32(0)
    assert n == len(item_mids)
    pos = 4
    box_fixed = defaultdict(set)
    box_rand = defaultdict(set)
    for i in range(n):
        pos += 4
        m_i, s_i = item_mids[i]
        while True:
            t = u32(pos)
            pos += 4
            if t == 0xEDEDEDED:
                break
            if t == 10:
                pos += 64
                continue
            sz = u32(pos + 4)
            b0 = pos + 8
            if t == 7 and sz >= 80:
                for k in range(10):
                    nid, amt = struct.unpack_from('<II', body, b0 + k * 8)
                    m, s = nid & 0xffff, nid >> 16
                    if (m, s) not in ((65535, 65535), (0, 0)):
                        box_fixed[(m_i, s_i)].add((m, s))
            elif t == 8 and sz >= 4:
                num = u32(b0)
                if 0 < num < 500 and 4 + num * 8 <= sz:
                    for k in range(num):
                        rate, nid = struct.unpack_from('<fI', body, b0 + 4 + k * 8)
                        m, s = nid & 0xffff, nid >> 16
                        if (m, s) not in ((65535, 65535), (0, 0)):
                            box_rand[(m_i, s_i)].add((m, s))
            pos = b0 + sz
    assert pos == len(body)
    return box_fixed, box_rand

# ------------------------- item.isf ItemStrTable lookup for README samples -------------------------
def parse_isf_names_and_mids(body):
    u32 = lambda o: struct.unpack_from('<I', body, o)[0]
    n = u32(0)
    pos = 4
    out = []
    for i in range(n):
        pos += 4
        mid, sid, sk = 0, 0, ''
        while True:
            t = u32(pos)
            pos += 4
            if t == 0xEDEDEDED:
                break
            if t == 10:
                pos += 64
                continue
            sz = u32(pos + 4)
            b0 = pos + 8
            if t == 1:
                nid = u32(b0)
                mid, sid = nid & 0xffff, nid >> 16
                sl = u32(b0 + 8)
                sk = bytes(body[b0 + 12:b0 + 12 + sl]).split(b'\x00')[0].decode('latin1')
            pos = b0 + sz
        out.append((mid, sid, sk))
    return out

# ------------------------- Edit operations -------------------------
ALLOWED_ORES = {(11, 0), (11, 1), (11, 4), (11, 6)}
ORE_SPEC_CUT = {196, 601}
GEAR_SPEC_CUT = {100, 475, 602, 610, 611, 616, 617}
EMPTY_AFTER_GUN_MOVE_SPECS = {481, 482}
ALL_COMMENT_SPECS = ORE_SPEC_CUT | GEAR_SPEC_CUT | EMPTY_AFTER_GUN_MOVE_SPECS
PARK_POOL = 1900
CLASS4_ALL_MASK = 0x3cf   # GLCC_ALL in GLCharDefine.h = Fighter/Arms/Archer/Spirit (M&W)
EXTREME_CLASS = 0x30      # GLCC_EXTREME (M=0x10 | W=0x20)

def rebuild_zip(in_zip_bytes, replacements_by_realname):
    zin = zipfile.ZipFile(io.BytesIO(in_zip_bytes), 'r')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zout:
        zout.comment = zin.comment
        for zi in zin.infolist():
            data = replacements_by_realname[zi.filename] if zi.filename in replacements_by_realname else zin.read(zi.filename)
            zout.writestr(copy.copy(zi), data)
    zin.close()
    return buf.getvalue()

def build_patches(client_files):
    logs = []
    def log(s):
        print(s, flush=True)
        logs.append(str(s))

    g_raw = client_files['data/glogic/glogic.rcc']
    gs_raw = client_files['data/glogicserver/glogicserver.rcc']
    xml_raw = client_files['data/gui/gameextext.xml']
    cfg_raw = client_files['config.ini']

    log('Input MD5 glogic.rcc=' + hashlib.md5(g_raw).hexdigest() + ' size=' + str(len(g_raw)))
    log('Input MD5 glogicserver.rcc=' + hashlib.md5(gs_raw).hexdigest() + ' size=' + str(len(gs_raw)))

    zg_in = zipfile.ZipFile(io.BytesIO(g_raw), 'r')
    zgs_in = zipfile.ZipFile(io.BytesIO(gs_raw), 'r')
    g_names = zg_in.namelist()
    gs_names = zgs_in.namelist()
    g_lower_map = {n.lower(): n for n in g_names}
    gen_entries = [n for n in gs_names if n.lower().endswith('.genitem')]
    assert len(gen_entries) == 283, len(gen_entries)

    # ---- 1. Parse item.isf & move Extreme-only pooled items to PARK_POOL 1900 ----
    isf_real = g_lower_map['item.isf']
    isf_raw = zg_in.read(isf_real)
    isf_dec = ccrypt_dec(isf_raw)
    assert isf_dec[:6] == b'GLITEM', isf_dec[:6]
    isf_hdr = isf_dec[:132]
    body_orig = bytearray(isf_dec[132:].translate(DEC_T))
    body_new = bytearray(body_orig)
    items = parse_isf_records(body_orig)
    assert len(items) == 10405, len(items)
    max_rldw = max(it['rldw'] for it in items)
    max_rlup = max(it['rlup'] for it in items)
    log(f'item.isf records={len(items)} max(wReqLevelDW)={max_rldw} max(wReqLevelUP)={max_rlup}')

    # Check pool 1900 unused originally
    orig_pool_1900 = sum(1 for it in items if it['spec'] == PARK_POOL)
    assert orig_pool_1900 == 0, orig_pool_1900

    moved_count_by_emtype = Counter()
    moved_from_pool = Counter()
    allowed_diff_ranges = []
    item_mid_sid = []
    moved_keys = set()
    for it in items:
        item_mid_sid.append((it['mid'], it['sid']))
        sp = it['spec']
        rcc = it['rcc']
        # Extreme-only restriction: dwReqCharClass != 0 and has NO bit for any of the 4 classic classes
        is_extreme_only_class = (rcc != 0 and (rcc & CLASS4_ALL_MASK) == 0)
        assert not is_extreme_only_class or rcc == EXTREME_CLASS, hex(rcc)
        if sp != 0 and is_extreme_only_class:
            assert sp != PARK_POOL and 0 < sp < 2048
            for b0 in it['t6_offs']:
                struct.pack_into('<I', body_new, b0, PARK_POOL)
                allowed_diff_ranges.append((b0, b0 + 4))
            moved_count_by_emtype[it['emtype']] += 1
            moved_from_pool[sp] += 1
            moved_keys.add((it['mid'], it['sid']))

    # Assert changed bytes all inside allowed t==6 dwSpecID fields
    diff_positions = [i for i in range(len(body_orig)) if body_orig[i] != body_new[i]]
    allowed_set = set()
    for s, e in allowed_diff_ranges:
        allowed_set.update(range(s, e))
    assert set(diff_positions).issubset(allowed_set), 'unexpected bytes modified in item.isf!'
    moved_total = sum(moved_count_by_emtype.values())
    assert moved_total == 631, moved_total
    assert moved_count_by_emtype == Counter({0: 542, 3: 73, 57: 16}), moved_count_by_emtype

    # Build original spec map & new spec map for closure verification (only items with valid pool)
    orig_items_spec = {}
    new_items_spec = {}
    orig_pool_sets = defaultdict(set)
    new_pool_sets = defaultdict(set)
    by_nid_info = {}
    for it in items:
        k = (it['mid'], it['sid'])
        by_nid_info.setdefault(k, it)
        orig_items_spec[k] = it['spec']
        nsp = PARK_POOL if k in moved_keys else it['spec']
        new_items_spec[k] = nsp
        if it['spec'] != 0:
            orig_pool_sets[it['spec']].add(k)
        if nsp != 0 and nsp != PARK_POOL:
            new_pool_sets[nsp].add(k)

    isf_new_enc = ccrypt_enc(isf_hdr + bytes(body_new).translate(ENC_T))
    assert len(isf_new_enc) == len(isf_raw), 'item.isf encrypted size changed!'
    isf_dec_chk = ccrypt_dec(isf_new_enc)
    assert isf_dec_chk[:132] == isf_hdr
    assert isf_dec_chk[132:].translate(DEC_T) == bytes(body_new)
    log(f'item.isf OK: moved {moved_total} Extreme-only items (equip {moved_count_by_emtype[0]}, gun skillbooks {moved_count_by_emtype[3]}, gun grenades {moved_count_by_emtype[57]}) to unused pool {PARK_POOL}; all {len(items)} records kept; byte length unchanged.')

    # ---- 2. default.charclass: max lv 210 -> 200 ----
    dc_real = g_lower_map['default.charclass']
    dc_ver, dc_plain = dec_rcc_text(zg_in.read(dc_real))
    dc_out = []
    cnt_wmax = 0
    cnt_wex = 0
    kw1 = b'wMAX_LEVEL'
    kw2 = b'wMAX_EXTREME_LEVEL'
    for ln in dc_plain.splitlines(keepends=True):
        ls = ln.lstrip()
        if ls.startswith(kw1) and ls[len(kw1):len(kw1)+1] in (b' ', b'\t'):
            nl, n1 = re.subn(rb'(?m)^(\s*wMAX_LEVEL\s+)210(\s|$)', rb'\g<1>200\g<2>', ln, count=1)
            assert n1 == 1, ('wMAX_LEVEL line unexpected', ln)
            dc_out.append(nl)
            cnt_wmax += 1
        elif ls.startswith(kw2) and ls[len(kw2):len(kw2)+1] in (b' ', b'\t'):
            nl, n2 = re.subn(rb'(?m)^(\s*wMAX_EXTREME_LEVEL\s+)210(\s|$)', rb'\g<1>200\g<2>', ln, count=1)
            assert n2 == 1, ('wMAX_EXTREME_LEVEL line unexpected', ln)
            dc_out.append(nl)
            cnt_wex += 1
        else:
            dc_out.append(ln)
    assert cnt_wmax == 1 and cnt_wex == 1, (cnt_wmax, cnt_wex)
    dc_new_plain = b''.join(dc_out)
    dc_new = enc_rcc(dc_new_plain, dc_ver)
    assert dec_rcc_text(dc_new)[1].rstrip(b'\x00') == dc_new_plain.rstrip(b'\x00')
    log(f'default.charclass OK: wMAX_LEVEL & wMAX_EXTREME_LEVEL 210 -> 200 (ver={dc_ver}).')

    # ---- 3. NPC shop .crowsale edits ----
    shop_spec_names = {}
    # build item -> emtype map already in by_nid_info
    helper_real = g_lower_map.get('inven_helper_3.crowsale')
    db3_real = g_lower_map.get('databall3.crowsale')
    assert helper_real and db3_real, ('missing crowsale entries', bool(helper_real), bool(db3_real))

    # Inven_Helper_3: replace 10 lines selling MID=11, SID in 11..20 with cycling allowed ores keeping [x,y]
    hv, hp = dec_rcc_text(zg_in.read(helper_real))
    ore_cycle = [(11, 0), (11, 1), (11, 4), (11, 6)]
    replaced_ore_shop = 0
    helper_new_lines = []
    helper_pos_before = []
    helper_pos_after = []
    for ln in hp.splitlines(keepends=True):
        t = cs_toks(ln)
        ci = cs_item_pos(t)
        if ci and not ln.lstrip().startswith(b'//') and ci[0] == 11 and 11 <= ci[1] <= 20 and ci[2]:
            new_ore = ore_cycle[replaced_ore_shop % 4]
            pat = re.compile(rb'\[\s*' + str(ci[0]).encode() + rb'\s*,\s*' + str(ci[1]).encode() + rb'\s*\]')
            matches = list(pat.finditer(ln))
            assert len(matches) == 1, ('cInventory pattern not unique', ln)
            pos_m = re.search(rb'\[\s*\d+\s*,\s*\d+\s*\]', ln)
            pos_txt = pos_m.group(0) if pos_m else None
            repl = f'[{new_ore[0]}, {new_ore[1]}]'.encode()
            nl = ln[:matches[0].start()] + repl + ln[matches[0].end():]
            helper_new_lines.append(nl)
            replaced_ore_shop += 1
            helper_pos_before.append(pos_txt)
            m2 = re.search(rb'\[\s*\d+\s*,\s*\d+\s*\]', nl)
            helper_pos_after.append(m2.group(0) if m2 else None)
        else:
            helper_new_lines.append(ln)
    assert replaced_ore_shop == 10, replaced_ore_shop
    assert helper_pos_before == helper_pos_after
    hp_new = b''.join(helper_new_lines)
    hp_rows = parse_cs_cinv_rows(hp_new)
    assert len(hp_rows) == len(parse_cs_cinv_rows(hp)), 'cInventory row count changed'
    assert all(len(r) == 13 for r in hp_rows), 'dwPARAM_NUM/size mismatch in Inven_Helper_3'
    assert all(cs_item_pos(r)[1] not in range(11, 21) for r in hp_rows if cs_item_pos(r) and cs_item_pos(r)[0] == 11)
    helper_new_enc = enc_rcc(hp_new, hv)
    assert dec_rcc_text(helper_new_enc)[1].rstrip(b'\x00') == hp_new.rstrip(b'\x00')
    log('Inven_Helper_3.crowsale OK: 10 resist-ore slots replaced with allowed 4 ores (11/0, 11/1, 11/4, 11/6 cycling), positions & counts unchanged.')

    # databall3: comment out cInventory lines whose item emtype == 6 and item not in ALLOWED_ORES
    dbv, dbp = dec_rcc_text(zg_in.read(db3_real))
    db_new_lines = []
    db_commented = []
    for ln in dbp.splitlines(keepends=True):
        t = cs_toks(ln)
        ci = cs_item_pos(t)
        stripped_first = t[0] if t else b''
        if ci and stripped_first == b'cInventory':
            m_i, s_i, _ = ci
            it_info = by_nid_info.get((m_i, s_i))
            emt = it_info['emtype'] if it_info else None
            if emt == 6 and (m_i, s_i) not in ALLOWED_ORES:
                db_new_lines.append(b'//' + ln)
                db_commented.append((m_i, s_i))
                continue
        db_new_lines.append(ln)
    assert sorted(db_commented) == [(190, 1), (190, 2), (190, 40), (190, 41)], db_commented
    dbp_new = b''.join(db_new_lines)
    db_rows = parse_cs_cinv_rows(dbp_new)
    orig_db_rows = parse_cs_cinv_rows(dbp)
    assert len(db_rows) == len(orig_db_rows) - 4 and len(db_rows) > 0 and all(len(r) == len(orig_db_rows[0]) for r in db_rows), (len(db_rows), Counter(len(r) for r in db_rows))
    db_new_enc = enc_rcc(dbp_new, dbv)
    assert dec_rcc_text(db_new_enc)[1].rstrip(b'\x00') == dbp_new.rstrip(b'\x00')
    log(f'databall3.crowsale OK: commented {len(db_commented)} non-4 ore lines {db_commented}; active cInventory rows now {len(db_rows)} of original {len(orig_db_rows)} (all same param count {len(orig_db_rows[0])}).')

    # ---- Rebuild glogic.rcc ----
    g_repl = {
        isf_real: isf_new_enc,
        dc_real: dc_new,
        helper_real: helper_new_enc,
        db3_real: db_new_enc,
    }
    g_new_bytes = rebuild_zip(g_raw, g_repl)
    zg_chk = zipfile.ZipFile(io.BytesIO(g_new_bytes), 'r')
    assert zg_chk.namelist() == g_names, 'glogic.rcc entry list/order changed'
    unchanged_bad = []
    for n in g_names:
        if n not in g_repl and zg_chk.read(n) != zg_in.read(n):
            unchanged_bad.append(n)
    assert not unchanged_bad, ('unchanged glogic entries differ', unchanged_bad[:5])
    # Verify ALL .crowsale in rebuilt glogic.rcc sell ONLY the 4 ores for emtype==6
    non4_shop_o6 = []
    allowed_shop_o6 = Counter()
    cs_files_count = 0
    for n in zg_chk.namelist():
        if not n.lower().endswith('.crowsale'):
            continue
        cs_files_count += 1
        try:
            _, p = dec_rcc_text(zg_chk.read(n))
        except Exception:
            continue
        if b'cInventory' not in p:
            continue
        for r in parse_cs_cinv_rows(p):
            ci = cs_item_pos(r)
            if ci:
                m_i, s_i = ci[0], ci[1]
                info = by_nid_info.get((m_i, s_i))
                if info and info['emtype'] == 6:
                    if (m_i, s_i) in ALLOWED_ORES:
                        allowed_shop_o6[(m_i, s_i)] += 1
                    else:
                        non4_shop_o6.append((n, m_i, s_i))
    assert cs_files_count == 144, cs_files_count
    assert not non4_shop_o6, ('shops still sell non-4 emtype6', non4_shop_o6)
    log(f'Shops check OK: scanned {cs_files_count} .crowsale files; ONLY emtype==6 sold by NPCs = {sorted(allowed_shop_o6.items())}.')

    # ---- 4. .genitem ITEMSPEC comments in ALL 283 .genitem ----
    comment_counts_all = Counter()
    comment_counts_mob_placeholder = Counter()
    touched_files = 0
    ver_counts = Counter()
    gs_repl = {}
    overflow_files = []
    bad_token_counts = []

    # mob files from crowd.mnsf inside glogic.rcc
    numcrow, mob_gen, mob_qt, direct = walk_crows(zg_in.read('crow.mnsf'))
    gen_by_low = {n.lower(): n for n in gen_entries}
    mob_gen_real = sorted(set(gen_by_low[f] for f in mob_gen if f in gen_by_low))
    mob_qt_real = sorted(set(gen_by_low[f] for f in mob_qt if f in gen_by_low))
    mob_gen_low_set = set(n.lower() for n in mob_gen_real)
    log(f'crow.mnsf OK: crows={numcrow}, mob-used genitem files present={len(mob_gen_real)}, mob-used qtgenitem present={len(mob_qt_real)}, direct wgir>0 NIDs={len(direct)}')

    # First count on original files to verify pool 1900 not referenced and ITEMID/token sanity
    orig_park_refs = 0
    for en in gen_entries:
        _, p = dec_rcc_text(zgs_in.read(en))
        for line in gltex_lines(p):
            t = gen_toks(line)
            if t and t[0] == b'ITEMSPEC' and len(t) == 3 and t[1].isdigit() and int(t[1]) == PARK_POOL:
                orig_park_refs += 1
    assert orig_park_refs == 0, ('pool 1900 referenced originally!', orig_park_refs)

    comment_counts_mob = Counter()
    files_touch_mob = 0
    for en in gen_entries:
        en_raw = zgs_in.read(en)
        v, p = dec_rcc_text(en_raw)
        ver_counts[v] += 1
        # roundtrip check on original first (ensures codec exact for this file)
        assert enc_rcc(p, v) == en_raw, ('genitem codec roundtrip fail', en)
        out_lines = []
        cfile = 0
        cmob = 0
        for ln in p.splitlines(keepends=True):
            # Use code portion without line ending and without NUL padding (matches CBaseString -> GetNextLine -> c_str)
            code_ln = ln.rstrip(b'\r\n')
            nul = code_ln.find(b'\x00')
            if nul != -1:
                code_ln = code_ln[:nul]
            t = gen_toks(code_ln)
            if t and t[0] == b'ITEMSPEC':
                if len(t) != 3:
                    bad_token_counts.append((en, t[:5]))
                else:
                    try:
                        sp = int(t[1])
                    except ValueError:
                        sp = None
                    if sp in ALL_COMMENT_SPECS:
                        out_lines.append(b'//' + ln)
                        comment_counts_all[sp] += 1
                        cfile += 1
                        if en.lower() in mob_gen_low_set:
                            comment_counts_mob[sp] += 1
                        continue
            out_lines.append(ln)
        p_new = b''.join(out_lines)
        if cfile > 0:
            touched_files += 1
        if en.lower() in mob_gen_low_set and cfile > 0:
            files_touch_mob += 1
        # Verify post-edit overflow constraints using faithful gltex parser
        ispec = 0
        iid = 0
        for line in gltex_lines(p_new):
            t = gen_toks(line)
            if t and t[0] == b'ITEMSPEC':
                ispec += 1
            elif t and t[0] == b'ITEMID':
                iid += 1
        if ispec > 30 or ispec + iid > 30:
            overflow_files.append((en, ispec, iid))
        new_raw = enc_rcc(p_new, v)
        if cfile > 0 or new_raw != en_raw:
            gs_repl[en] = new_raw
            # decrypt back and confirm identity
            vv2, pp2 = dec_rcc_text(new_raw)
            assert vv2 == v and pp2[:len(p_new)] == p_new and set(pp2[len(p_new):]) <= {0}

    assert not bad_token_counts, ('active ITEMSPEC lines with != 3 tokens', bad_token_counts[:5])
    assert not overflow_files, ('EMGSPEC overflow after edits', overflow_files)
    assert sum(ver_counts.values()) == 283 and ver_counts[4] == 19, ver_counts

    gs_new_bytes = rebuild_zip(gs_raw, gs_repl)
    zgs_chk = zipfile.ZipFile(io.BytesIO(gs_new_bytes), 'r')
    assert zgs_chk.namelist() == gs_names
    for n in gs_names:
        if n not in gs_repl:
            assert zgs_chk.read(n) == zgs_in.read(n), ('unchanged glogicserver entry differs', n)
        else:
            _, p2 = dec_rcc_text(zgs_chk.read(n))
            assert p2 == dec_rcc_text(gs_repl[n])[1]
    log(f'.genitem OK: commented {sum(comment_counts_all.values())} ITEMSPEC lines across {touched_files}/283 .genitem files (sizes & ver=4/5 preserved: {dict(ver_counts)}).')
    log(f'  Lines commented (all 283 files, by pool): {dict(sorted(comment_counts_all.items()))}')
    log(f'  Lines commented (on {len(mob_gen_real)} mob-used files, by pool): {dict(sorted(comment_counts_mob.items()))}')

    # ---- 5. Full simulation of mob-drop closure AFTER edits on REBUILT bytes ----
    # Re-parse item records from rebuilt item.isf bytes
    isf_chk_dec = ccrypt_dec(zg_chk.read(isf_real))
    body_after = isf_chk_dec[132:].translate(DEC_T)
    items_after = parse_isf_records(body_after)
    assert len(items_after) == 10405
    for a, b in zip(items, items_after):
        assert a['mid'] == b['mid'] and a['sid'] == b['sid'] and a['emtype'] == b['emtype'] and a['rcc'] == b['rcc']
        expected_sp = PARK_POOL if ((a['mid'], a['sid']) in moved_keys and a['spec'] != 0) else a['spec']
        assert b['spec'] == expected_sp, ('item.isf spec mismatch', a['mid'], a['sid'], b['spec'], expected_sp)

    pool_after = defaultdict(set)
    for it in items_after:
        if 0 < it['spec'] < 2048:
            pool_after[it['spec']].add((it['mid'], it['sid']))

    emt_after = {}
    for it in items_after:
        emt_after.setdefault((it['mid'], it['sid']), it['emtype'])
    rcc30_nids = set((it['mid'], it['sid']) for it in items_after if it['rcc'] != 0 and (it['rcc'] & CLASS4_ALL_MASK) == 0)

    box_fixed, box_rand = parse_boxes(body_after, [(it['mid'], it['sid']) for it in items_after])

    # Simulate drops obtainable from mob-used .genitem files (154): ITEMSPEC active lines, ITEMID active lines, QTITEM of mob_qt files, direct crow drops
    base_reach = set(direct)
    for en_real in mob_gen_real:
        _, p = dec_rcc_text(zgs_chk.read(en_real))
        for line in gltex_lines(p):
            t = gen_toks(line)
            if not t:
                continue
            if t[0] == b'ITEMSPEC' and len(t) == 3 and t[1].isdigit():
                sp = int(t[1])
                if 0 < sp < 2048:
                    base_reach |= pool_after.get(sp, set())
            elif t[0] == b'ITEMID' and len(t) == 4:
                try:
                    m = int(t[1]); s = int(t[2])
                    if (m, s) in emt_after:
                        base_reach.add((m, s))
                except ValueError:
                    pass

    qt_items = set()
    for en_real in mob_qt_real:
        _, p = dec_rcc_text(zgs_chk.read(en_real))
        for line in gltex_lines(p):
            t = gen_toks(line)
            if t and t[0] == b'QTITEM' and len(t) >= 3 and t[1].isdigit() and t[2].isdigit():
                qt_items.add((int(t[1]), int(t[2])))

    reach = set(base_reach) | set(qt_items)
    while True:
        nr = set(reach)
        for b in reach:
            nr |= box_fixed.get(b, set()) | box_rand.get(b, set())
        if nr == reach:
            break
        reach = nr

    o6_reach = sorted(nid for nid in reach if emt_after.get(nid) == 6)
    ext_only_reach = sorted(nid for nid in reach if nid in rcc30_nids)
    log(f'MOB-DROP CLOSURE simulation AFTER patch: emtype==6 ores = {o6_reach}, Extreme-only (GLCC_EXTREME only) items = {len(ext_only_reach)}')
    assert set(o6_reach) == ALLOWED_ORES, ('4-ore closure failed', o6_reach)
    assert len(ext_only_reach) == 0, ('Extreme-only items reachable from mob drops!', ext_only_reach[:20])

    # Spec 191 mob-used files & Spec 198 mob-used files counts for README
    mob_s191_files = 0
    mob_s191_lines = 0
    mob_s198_files = 0
    mob_s198_lines = 0
    for en_real in mob_gen_real:
        _, p = dec_rcc_text(zgs_chk.read(en_real))
        f191 = f198 = l191 = l198 = 0
        for line in gltex_lines(p):
            t = gen_toks(line)
            if t and t[0] == b'ITEMSPEC' and len(t) == 3 and t[1].isdigit():
                sp = int(t[1])
                if sp == 191:
                    f191 = 1; l191 += 1
                elif sp == 198:
                    f198 = 1; l198 += 1
        if f191:
            mob_s191_files += 1; mob_s191_lines += l191
        if f198:
            mob_s198_files += 1; mob_s198_lines += l198
    log(f'Spec 191 kept: {mob_s191_lines} active lines on {mob_s191_files} mob files. Spec 198 kept: {mob_s198_lines} active lines on {mob_s198_files} mob files.')
    log('Max level spec check: pools remaining non-1900 with items: ' + str(len(new_pool_sets)))

    # ---- 6. gameextext.xml & config.ini ----
    xd = ccrypt_dec(xml_raw)
    assert xd.startswith(b'\xef\xbb\xbf'), 'gameextext.xml expected UTF-8 BOM'
    xs = xd.decode('utf-8')
    mblk = re.search(rb'<WORD[^>]*Id="SERVER_NAME"[^>]*>.*?</WORD>', xd, flags=re.S)
    assert mblk, 'SERVER_NAME block not found'
    blk = mblk.group(0)
    assert blk.count(b'<VALUE') == 10, ('SERVER_NAME expected 10 VALUE entries', blk.count(b'<VALUE'))
    nb, ncnt = re.subn(rb'(<VALUE[^>]*Index="0"[^>]*>)([^<]*)(</VALUE>)', rb'\g<1>Ran Online EP3\g<3>', blk, count=1)
    assert ncnt == 1 and b'Ran Online EP3' in nb
    # ensure indices 1..9 unchanged inside block
    vals_orig = re.findall(rb'<VALUE[^>]*>([^<]*)</VALUE>', blk)
    vals_new = re.findall(rb'<VALUE[^>]*>([^<]*)</VALUE>', nb)
    assert vals_new[0] == b'Ran Online EP3' and vals_new[1:] == vals_orig[1:], 'other SERVER_NAME indices changed!'
    xd_new = xd[:mblk.start()] + nb + xd[mblk.end():]
    assert xd_new.startswith(b'\xef\xbb\xbf')
    xml_new = ccrypt_enc(xd_new)
    assert ccrypt_dec(xml_new) == xd_new
    log(f'gameextext.xml OK: SERVER_NAME Index="0" "{vals_orig[0].decode("utf-8", "replace")}" -> "Ran Online EP3" (indices 1..9 & SERVER_CHANNEL untouched).')

    # config.ini [title] section title= -> Ran Online EP3 (keep all URLs!)
    cfg_out = []
    in_title_sec = False
    cfg_done = 0
    for ln in cfg_raw.splitlines(keepends=True):
        ls = ln.strip()
        if ls.startswith(b'[') and b']' in ls:
            in_title_sec = (ls.split(b']', 1)[0].lower() == b'[title')
        if in_title_sec and ls.lower().startswith(b'title') and b'=' in ls:
            eq = ln.index(b'=')
            prefix = ln[:eq + 1]
            # preserve EOL
            eol = b'\r\n' if ln.endswith(b'\r\n') else (b'\n' if ln.endswith(b'\n') else b'')
            ln_new = prefix + b' Ran Online EP3' + eol
            cfg_out.append(ln_new)
            cfg_done += 1
            in_title_sec = False
        else:
            cfg_out.append(ln)
    assert cfg_done == 1, ('config.ini title line count', cfg_done)
    cfg_new = b''.join(cfg_out)
    for m_url in re.findall(rb'https?://[^\s\r\n]+', cfg_raw):
        assert m_url in cfg_new, ('URL missing in config.ini', m_url)
    log('config.ini OK: [title] title -> Ran Online EP3; all URLs preserved byte-identical.')

    # ---- 7. Verify patch_param_title_bytes on real param.ini in memory if provided ----
    if 'param.ini' in client_files and client_files['param.ini']:
        pr_raw = client_files['param.ini']
        pr_new = patch_param_title_bytes(pr_raw)
        _, pr_plain = dec_param(pr_new)
        assert b'Title= Ran Online EP3' in pr_plain
        # never log param contents
        log('param.ini Title patch self-test OK (in memory only; Title updated and all preceding settings kept byte-identical).')

    # README item lists for disclosure
    imap = {}
    for n in zg_in.namelist():
        if n.lower() == 'itemstrtable.txt':
            _, txt = dec_rcc_text(zg_in.read(n))
            for ln in txt.decode('cp874', errors='replace').splitlines():
                parts = ln.strip().split('\t')
                if len(parts) >= 2 and parts[0].strip():
                    imap[parts[0].strip()] = parts[1].strip()
    key_list = parse_isf_names_and_mids(body_orig)
    # Build nice names map by (mid,sid) from strkey:
    nid_name = {}
    for idx_r, (m, s, sk) in enumerate(key_list):
        nid_name.setdefault((m, s), imap.get(sk, sk) or f'{m}/{s}')
    # Note: imap keys are cp874 strings, sk is latin1 decoded key like 'IN_159_001' (pure ASCII -> fine!)
    def names_for_spec(sp, keep_extreme=False, limit=8):
        ks = sorted(k for k in orig_pool_sets.get(sp, set()) if (keep_extreme or k not in moved_keys))
        ns = [nid_name.get(k, str(k)) for k in ks]
        return ns[:limit]

    # Remaining pool composition stats for key kept pools (all, not just mob)
    kept_summary_pools = [89, 91, 92, 93, 94, 95, 540, 550, 425, 426, 427, 464, 465, 466, 468, 470, 599]

    glogic_patched = g_new_bytes
    gs_patched = gs_new_bytes

    stats = {
        'items_total': len(items_after),
        'moved_total': moved_total,
        'moved_equip': moved_count_by_emtype[0],
        'moved_skillbook': moved_count_by_emtype[3],
        'moved_grenade': moved_count_by_emtype[57],
        'moved_from_pools_sorted': sorted(moved_from_pool.items()),
        'park_pool': PARK_POOL,
        'comment_counts_all': dict(sorted(comment_counts_all.items())),
        'comment_counts_mob': dict(sorted(comment_counts_mob.items())),
        'touched_gen_files': touched_files,
        'ver_counts': dict(ver_counts),
        'shop_o6_allowed_counts': dict(sorted((f'{m}/{sd}', c) for (m, sd), c in allowed_shop_o6.items())),
        'allowed_ores_names': {str(k): nid_name.get(k, str(k)) for k in sorted(ALLOWED_ORES)},
        'mob_gen_files_n': len(mob_gen_real),
        'mob_qt_files_n': len(mob_qt_real),
        'numcrow': numcrow,
        'direct_n': len(direct),
        'max_rldw': max_rldw,
        'max_rlup': max_rlup,
        's191_mob_files': mob_s191_files,
        's191_mob_lines': mob_s191_lines,
        's198_mob_files': mob_s198_files,
        's198_mob_lines': mob_s198_lines,
        'cut_pool_details': {},
        'kept_pool_details': {},
        'md5_orig_glogic': hashlib.md5(g_raw).hexdigest(),
        'md5_orig_gs': hashlib.md5(gs_raw).hexdigest(),
        'md5_new_glogic': hashlib.md5(glogic_patched).hexdigest(),
        'md5_new_gs': hashlib.md5(gs_patched).hexdigest(),
    }
    for sp in sorted(ALL_COMMENT_SPECS):
        all_ks = sorted(orig_pool_sets.get(sp, set()))
        non_gun_ks = [k for k in all_ks if k not in moved_keys]
        stats['cut_pool_details'][sp] = {
            'total': len(all_ks),
            'moved_extreme': len([k for k in all_ks if k in moved_keys]),
            'kept_in_isf_unrolled': len(non_gun_ks),
            'sample_kept_names': [nid_name.get(k, str(k)) for k in non_gun_ks[:6]],
        }
    for sp in kept_summary_pools:
        ks = sorted(new_pool_sets.get(sp, set()))
        stats['kept_pool_details'][sp] = {
            'after_n': len(ks),
            'rldw_min': min((by_nid_info[k]['rldw'] for k in ks), default=0),
            'rldw_max': max((by_nid_info[k]['rldw'] for k in ks), default=0),
            'sample_names': [nid_name.get(k, str(k)) for k in ks[:6]],
        }

    files_out = {
        'glogic.rcc': glogic_patched,
        'glogicserver.rcc': gs_patched,
        'gameextext.xml': xml_new,
        'config.ini': cfg_new,
    }
    return files_out, stats, logs


# ============================================================================
# Standalone local tools (shipped inside the patch zip; never push param.ini itself)
# ============================================================================
PATCH_PARAM_PY_SRC = '# -*- coding: utf-8 -*-\n# Local helper: changes ONLY the window Title value in param.ini to "Ran Online EP3".\n# Keeps option.ini, RCCPassword, LoginAddress and all other keys unchanged.\n# Creates param.ini.bak_ep3 once (never overwrites an existing backup).\nimport os\nimport re\nimport sys\nimport shutil\n\ntry:\n    from Crypto.Cipher import AES\nexcept ImportError:\n    import subprocess\n    subprocess.run([sys.executable, \'-m\', \'pip\', \'install\', \'-q\', \'pycryptodome\'], check=True)\n    from Crypto.Cipher import AES\n\nKEYS = [\n    "fjiw239rnisf9342",\n    "0in123joydn11ps9",\n    "skrkrhtlvdj!@#wpfrmfjgrpgo!@#$qk",\n    "Ball!naja@rREffewf$#!1fe@#$32a4@kk",\n    "32165479@#!$!@EWCXCXZDASDFIO*#@",\n]\nKL = [16, 16, 32, 32, 32]\nNEW_TITLE_BYTES = b\'Ran Online EP3\'\n\ndef get_key(v):\n    assert 1 <= v <= 5\n    return KEYS[v - 1].encode(\'latin1\').ljust(KL[v - 1], b\'\\x00\')[:KL[v - 1]]\n\ndef dec_param(raw):\n    ver = int.from_bytes(raw[:4], \'little\')\n    assert 1 <= ver <= 5, \'unexpected param.ini version\'\n    n = (len(raw) - 4) // 16 * 16\n    pt = AES.new(get_key(ver), AES.MODE_ECB).decrypt(raw[4:4 + n])\n    return ver, pt\n\ndef enc_param(plain, ver):\n    pad = (-len(plain)) % 16\n    data = plain + b\'\\x00\' * pad\n    return ver.to_bytes(4, \'little\') + AES.new(get_key(ver), AES.MODE_ECB).encrypt(data)\n\ndef patch_param_title_bytes(raw):\n    ver, plain = dec_param(raw)\n    m = re.search(rb\'(?m)^[ \\t]*Title[ \\t]*=[^=\\r\\n\\x00]*\', plain)\n    if not m:\n        raise ValueError(\'Title key not found in param.ini\')\n    new_plain = plain[:m.start()] + b\'Title= \' + NEW_TITLE_BYTES + b\'\\r\\n\'\n    new_raw = enc_param(new_plain, ver)\n    # verify roundtrip before writing anything\n    v2, chk = dec_param(new_raw)\n    assert v2 == ver and chk == new_plain + b\'\\x00\' * ((-len(new_plain)) % 16) and chk.startswith(plain[:m.start()])\n    return new_raw\n\ndef main():\n    here = os.path.dirname(os.path.abspath(__file__))\n    candidates = []\n    if len(sys.argv) > 1:\n        arg = sys.argv[1]\n        candidates.append(arg if os.path.isfile(arg) else os.path.join(arg, \'param.ini\'))\n    candidates.append(os.path.join(here, \'param.ini\'))\n    candidates.append(os.path.join(os.getcwd(), \'param.ini\'))\n\n    target = None\n    for c in candidates:\n        if c and os.path.isfile(c):\n            target = os.path.abspath(c)\n            break\n    if not target:\n        print(\'ERROR: Could not find param.ini.\')\n        print(\'Run this script in the same folder as param.ini (next to MiniA.exe), or:\')\n        print(\'  python patch_param_title.py "C:\\\\path\\\\to\\\\param.ini"\')\n        return 2\n\n    bak = target + \'.bak_ep3\'\n    with open(target, \'rb\') as f:\n        orig = f.read()\n    if not os.path.exists(bak):\n        shutil.copy2(target, bak)\n        print(\'Backup created:\', bak)\n    else:\n        print(\'Backup already exists (kept unchanged):\', bak)\n\n    new_raw = patch_param_title_bytes(orig)\n    tmp = target + \'.tmp_ep3\'\n    with open(tmp, \'wb\') as f:\n        f.write(new_raw)\n    try:\n        os.replace(tmp, target)\n    except OSError:\n        shutil.move(tmp, target)\n    with open(target, \'rb\') as f:\n        written = f.read()\n    assert written == new_raw\n    print(\'SUCCESS: param.ini Title updated to "Ran Online EP3" ->\', target)\n    print(\'option.ini and all other settings in param.ini were not changed.\')\n    return 0\n\nif __name__ == \'__main__\':\n    sys.exit(main())\n'
PATCH_PARAM_PS1_SRC = 'param(\n    [string]$Target = ""\n)\n\n# Local helper: changes ONLY the Title value inside param.ini to "Ran Online EP3".\n# Uses built-in .NET AES (RijndaelManaged ECB) - no Python or extra software required.\n# Keeps option.ini, RCCPassword, LoginAddress and all other values unchanged.\n\nfunction Get-RccKey([int]$ver) {\n    $keys = @(\n        \'fjiw239rnisf9342\',\n        \'0in123joydn11ps9\',\n        \'skrkrhtlvdj!@#wpfrmfjgrpgo!@#$qk\',\n        \'Ball!naja@rREffewf$#!1fe@#$32a4@kk\',\n        \'32165479@#!$!@EWCXCXZDASDFIO*#@\'\n    )\n    $lens = @(16, 16, 32, 32, 32)\n    if ($ver -lt 1 -or $ver -gt 5) { throw "Unsupported param.ini version: $ver" }\n    $klen = $lens[$ver - 1]\n    $k = New-Object byte[] $klen\n    $kb = [System.Text.Encoding]::ASCII.GetBytes($keys[$ver - 1])\n    $n = [Math]::Min($kb.Length, $klen)\n    [Array]::Copy($kb, 0, $k, 0, $n)\n    return ,$k\n}\n\nfunction Invoke-AesEcb([byte[]]$data, [byte[]]$key, [bool]$decrypt) {\n    $aes = New-Object System.Security.Cryptography.RijndaelManaged\n    try {\n        $aes.BlockSize = 128\n        $aes.Mode = [System.Security.Cryptography.CipherMode]::ECB\n        $aes.Padding = [System.Security.Cryptography.PaddingMode]::None\n        $aes.KeySize = $key.Length * 8\n        $aes.Key = $key\n        if ($decrypt) {\n            $t = $aes.CreateDecryptor()\n        } else {\n            $t = $aes.CreateEncryptor()\n        }\n        try {\n            return ,($t.TransformFinalBlock($data, 0, $data.Length))\n        } finally {\n            $t.Dispose()\n        }\n    } finally {\n        $aes.Clear()\n        $aes.Dispose()\n    }\n}\n\nfunction Convert-ParamBytes([byte[]]$raw, [bool]$isDecrypt, [int]$ver, [byte[]]$key) {\n    $clen = (($raw.Length - 4) - (($raw.Length - 4) % 16))\n    if ($clen -le 0) { throw "param.ini has no encrypted body" }\n    $body = New-Object byte[] $clen\n    [Array]::Copy($raw, 4, $body, 0, $clen)\n    if ($isDecrypt) {\n        return ,(Invoke-AesEcb $body $key $true)\n    } else {\n        return ,(Invoke-AesEcb $body $key $false)\n    }\n}\n\ntry {\n    $here = Split-Path -Parent $MyInvocation.MyCommand.Path\n    $cands = New-Object System.Collections.ArrayList\n    if ($Target -ne "") {\n        if ([System.IO.File]::Exists($Target)) {\n            [void]$cands.Add($Target)\n        } else {\n            [void]$cands.Add((Join-Path $Target \'param.ini\'))\n        }\n    }\n    [void]$cands.Add((Join-Path $here \'param.ini\'))\n    [void]$cands.Add((Join-Path (Get-Location).Path \'param.ini\'))\n\n    $paramPath = $null\n    foreach ($c in $cands) {\n        if ($c -and [System.IO.File]::Exists($c)) {\n            $paramPath = (Resolve-Path $c).Path\n            break\n        }\n    }\n    if (-not $paramPath) {\n        throw "Could not find param.ini. Put this file beside param.ini (next to MiniA.exe) or pass its path."\n    }\n\n    $orig = [System.IO.File]::ReadAllBytes($paramPath)\n    $ver = [int][System.BitConverter]::ToUInt32($orig, 0)\n    $key = Get-RccKey $ver\n    $plain = Convert-ParamBytes $orig $true $ver $key\n\n    $enc = [System.Text.Encoding]::GetEncoding(\'iso-8859-1\')\n    $s = $enc.GetString($plain)\n    $re = New-Object System.Text.RegularExpressions.Regex(\'(?m)^[ \\t]*Title[ \\t]*=[^=\\r\\n\\x00]*\')\n    $m = $re.Match($s)\n    if (-not $m.Success) { throw "Title key not found in param.ini" }\n\n    $newStr = $s.Substring(0, $m.Index) + "Title= Ran Online EP3`r`n"\n    $nb = $enc.GetBytes($newStr)\n    $pad = (16 - ($nb.Length % 16)) % 16\n    $padded = New-Object byte[] ($nb.Length + $pad)\n    [Array]::Copy($nb, 0, $padded, 0, $nb.Length)\n\n    # Re-wrap into [4-byte version] + AES blocks layout used by param.ini\n    $ct = Invoke-AesEcb $padded $key $false\n    $outRaw = New-Object byte[] (4 + $ct.Length)\n    [Array]::Copy($orig, 0, $outRaw, 0, 4)\n    [Array]::Copy($ct, 0, $outRaw, 4, $ct.Length)\n\n    # Verify decrypt roundtrip before writing to disk\n    $backPlain = Convert-ParamBytes $outRaw $true $ver $key\n    $backStr = $enc.GetString($backPlain)\n    if (-not $backStr.StartsWith($s.Substring(0, $m.Index)) -or -not $backStr.Contains(\'Title= Ran Online EP3\')) {\n        throw "Verification failed before writing"\n    }\n\n    $bak = $paramPath + \'.bak_ep3\'\n    if (-not [System.IO.File]::Exists($bak)) {\n        [System.IO.File]::Copy($paramPath, $bak)\n        Write-Host ("Backup created: " + $bak)\n    } else {\n        Write-Host ("Backup already exists (kept unchanged): " + $bak)\n    }\n\n    [System.IO.File]::WriteAllBytes($paramPath, $outRaw)\n    $written = [System.IO.File]::ReadAllBytes($paramPath)\n    $wPlain = Convert-ParamBytes $written $true $ver $key\n    if (-not $enc.GetString($wPlain).Contains(\'Title= Ran Online EP3\')) {\n        throw "Post-write verification failed"\n    }\n\n    Write-Host (\'SUCCESS: param.ini Title updated to "Ran Online EP3" -> \' + $paramPath) -ForegroundColor Green\n    Write-Host \'option.ini and all other settings in param.ini were not changed.\'\n    exit 0\n} catch {\n    Write-Host (\'ERROR: \' + $_.Exception.Message) -ForegroundColor Red\n    exit 1\n}\n'
RUN_PARAM_BAT_SRC = '@echo off\nREM Double-click this file to set param.ini Title to "Ran Online EP3" (no Python needed).\nREM You can also drag & drop param.ini (or its folder) onto this file.\nsetlocal\n"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0patch_param_title.ps1" %*\necho.\npause\nendlocal\n'

def build_readme_text(st):
    # Build Thai README from verified stats so every number & sample name matches the actual patch.
    L = []
    a = L.append
    a('=' * 76)
    a('แพตช์ Ran Online EP3  (4 อาชีพหลัก / หินเสริม 4 ชนิด / เลเวลสูงสุด 200)')
    a('ใช้คู่กับแพ็กเกจ EP3.rar ของคุณ — เป็นแพตช์แยกต่างหาก (Drop-in Patch)')
    a('=' * 76)
    a('')
    a('สรุปสั้นๆ: แพตช์ชุดนี้แก้เฉพาะไฟล์ข้อมูลเกม (.rcc / .xml / .ini) โดยไม่แตะต้องไฟล์ EP3.rar')
    a('บน Google Drive ของคุณ และไม่ได้ลบข้อมูลไอเทมใดๆ ออกจาก item.isf เลย ไอเทมทั้ง 10,405 เรคคอร์ด')
    a('ยังอยู่ครบเหมือนเดิม 100% ต่างกันแค่ว่า "ไอเทมบางกลุ่มไม่ได้รับมาจากการดรอปมอนสเตอร์" หรือ')
    a('"ไม่มีร้าน NPC ขายหินเสริมอื่นนอกจาก 4 ชนิดนี้"')
    a('')
    a('เนื่องจากก่อนหน้านี้คุณข้ามการเลือกตัวเลือกในระบบแชต เราจึงเดินหน้าตามค่าเริ่มต้นที่แจ้งไว้ล่วงหน้า')
    a('(ธีม EP3, 4 อาชีพหลัก, หินเสริม 4 ชนิด, เลเวลสูงสุด 200) และจัดทำรายการสิ่งที่ตัด/สิ่งที่เก็บไว้')
    a('ไว้ให้ตรวจสอบด้านล่างอย่างละเอียด หากต้องการปรับจุดไหน สามารถสั่งปรับได้เลย')
    a('')
    a('')
    a('----------------------------------------------------------------------')
    a('1) ไฟล์ที่แถมให้ในแพ็กเกจ Ran_Online_EP3_Patch.zip และตำแหน่งของมัน')
    a('----------------------------------------------------------------------')
    a('โฟลเดอร์ในไฟล์ ZIP ของแพตช์นี้ จัดเป็น 3 ส่วน:')
    a('  (ก) client/            -> ไฟล์พร้อมใช้สำหรับโฟลเดอร์ Client (โฟลเดอร์ที่มี MiniA.exe)')
    a('        - client/data/glogic/glogic.rcc             (ไปวางที่ <Client>/data/glogic/glogic.rcc)')
    a('        - client/data/glogicserver/glogicserver.rcc (ไปวางที่ <Client>/data/glogicserver/glogicserver.rcc)')
    a('        - client/data/gui/gameextext.xml            (ไปวางที่ <Client>/data/gui/gameextext.xml)')
    a('        - client/config.ini                         (ไปวางที่ <Client>/config.ini)')
    a('        - client/patch_param_title.py               (สคริปต์แก้ชื่อใน param.ini แบบใช้ Python)')
    a('        - client/patch_param_title.ps1              (สคริปต์แก้ชื่อใน param.ini แบบใช้ PowerShell - ไม่ต้องลง Python)')
    a('        - client/run_patch_param_title.bat          (ไฟล์สำหรับดับเบิลคลิก รัน .ps1 ข้างบนให้ทันที)')
    a('  (ข) server/            -> ไฟล์เดียวกันเป๊ะกับใน client/ แต่จัดโฟลเดอร์ไว้ให้คัดลอกลงฝั่งเซิร์ฟเวอร์ง่ายๆ')
    a('        - server/GLogic/glogic.rcc                  -> ไปแทนไฟล์ GLogic.rcc ใน Data/GLogic/ ของเซิร์ฟเวอร์')
    a('        - server/GLogicServer/glogicserver.rcc      -> ไปแทนไฟล์ GLogicServer.rcc ใน Data/GLogicServer/ ของเซิร์ฟเวอร์')
    a('  (ค) README_EP3.txt     -> คู่มือไฟล์นี้ (เก็บไว้ใน ZIP ด้วยเพื่อให้เปิดอ่านในเครื่องได้เลย)')
    a('')
    a('*** สำคัญมาก: ทำไมต้องวางทั้งฝั่ง Client และ Server ***')
    a('- ฝั่งเซิร์ฟเวอร์เป็นผู้สุ่มดรอปและกำหนดร้านค้า NPC จริง โดยอ่าน .genitem จาก GLogicServer.rcc')
    a('  และอ่าน item.isf / ร้านค้า (.crowsale) / ค่าคอนฟิก default.charclass จาก GLogic.rcc')
    a('- ฝั่ง Client ใช้ข้อมูลชุดเดียวกันนี้ในการแสดงผล รวมถึงดรอปพรีวิวของมอนสเตอร์ ร้านค้าที่เห็น')
    a('  และเพดานเลเวลที่แสดงในหน้าต่างต่างๆ หากวางฝั่งเดียว จะเกิดอาการไม่ตรงกัน (เช่น Server ไม่ดรอป')
    a('  แต่ Client ยังเห็นดรอปพรีวิวของเก่า หรือร้านค้าบังคับซื้อไม่ตรงกันได้)')
    a('- ดังนั้น ให้วางไฟล์ .rcc ที่แพตช์แล้วลงทั้งบนเครื่อง Client และบนโฟลเดอร์/เครื่องที่รัน Server')
    a('  (กรณี Server และ Client อยู่เครื่องเดียวกัน แต่แยกกันอยู่ 2 โฟลเดอร์ ก็คัดลอกใส่ให้ครบทั้ง 2 โฟลเดอร์)')
    a('')
    a('')
    a('----------------------------------------------------------------------')
    a('2) วิธีติดตั้ง (ทำตามลำดับ และสำรองไฟล์เดิมก่อนทุกครั้ง)')
    a('----------------------------------------------------------------------')
    a('0. ปิดตัวเกม (MiniA.exe) และโปรแกรมเซิร์ฟเวอร์ทั้งหมด ([1]SvrSession.exe, [2]SvrField.exe,')
    a('   [3]SvrAgent.exe, [4]SvrLogin.exe) ให้เรียบร้อยก่อน เพราะไฟล์ .rcc ถูกโหลดเข้าหน่วยความจำตอนเปิดโปรแกรม')
    a('')
    a('ขั้นที่ 1 — ฝั่ง Client')
    a('- หากคุณยังไม่ได้แตกไฟล์ไคลเอนต์: ใน EP3.rar ต้นฉบับ โปรแกรมเกมอยู่ในไฟล์ย่อย "Ran Online.zip"')
    a('  (อยู่ภายในโฟลเดอร์ Ran/ ใน EP3.rar) ให้แตกไฟล์ Ran Online.zip ออกมาเป็นโฟลเดอร์ Client ของคุณ')
    a('  (ภายใน Ran Online.zip จะมี MiniA.exe, config.ini, param.ini และโฟลเดอร์ data/ อยู่ในโฟลเดอร์เดียวกันเลย')
    a('   ไม่มีชื่อโฟลเดอร์ชั้นนอกครอบ — ดังนั้นเมื่อแตกออกมาให้วางไฟล์แพตช์ลงในโฟลเดอร์เดียวกับ MiniA.exe)')
    a('- แนะนำให้สำรองไฟล์เดิม 4 ไฟล์นี้ก่อน (คัดลอกไปเก็บไว้โฟลเดอร์อื่น เพื่อเอากลับคืนได้ทุกเมื่อ):')
    a('      data\\glogic\\glogic.rcc')
    a('      data\\glogicserver\\glogicserver.rcc')
    a('      data\\gui\\gameextext.xml')
    a('      config.ini')
    a('- คัดลอกไฟล์จากโฟลเดอร์ client/ ในแพ็กเกจแพตช์ ไปวางทับให้ตรงตามเส้นทางในโฟลเดอร์ Client ของคุณ')
    a('  (หรือเปิดโฟลเดอร์ client/ แล้วลากไฟล์/โฟลเดอร์ data กับ config.ini ไปวางในโฟลเดอร์ที่มี MiniA.exe)')
    a('')
    a('ขั้นที่ 2 — ฝั่ง Server (ต้องทำเพื่อให้มอนสเตอร์ดรอปของใหม่จริง)')
    a('- ในแพ็กเกจต้นฉบับ EP3.rar ไฟล์ glogicserver.rcc มีอยู่ 2 แห่ง (ต้นฉบับขนาด 283,045 ไบต์ทั้งคู่):')
    a('    1. ใน Ran Online.zip ที่ data/glogicserver/glogicserver.rcc (ฝั่งไคลเอนต์ — แพตช์ไปแล้วในขั้นที่ 1)')
    a('    2. ในไฟล์ CFG DATABASE GLOGICSERVER.rar ที่ CFG DATABASE GLOGICSERVER/glogicserver/glogicserver.rcc')
    a('  และไฟล์ glogic.rcc (ไฟล์ที่มี item.isf) อยู่ที่ data/glogic/glogic.rcc (ขนาดต้นฉบับ 1,889,586 ไบต์)')
    a('- ดูซอสเซิร์ฟเวอร์ของคุณ (FieldServer และ AgentServer ตั้งค่า bGLOGIC_ZIPFILE = TRUE และโหลดพาธ')
    a('  Data\\GLogic\\GLogic.rcc และ Data\\GLogicServer\\GLogicServer.rcc): ระบบอ่านไฟล์ .rcc จากโฟลเดอร์ของ')
    a('  โปรแกรมเซิร์ฟเวอร์ที่รันอยู่จริง')
    a('- วิธีที่ปลอดภัยและไม่พลาดที่สุด: คัดลอกไฟล์ที่แพตช์แล้วไปแทนที่ไฟล์ชื่อเดียวกัน "ทุกสำเนาที่ใช้งานจริง"')
    a('  - เอา glogic.rcc ที่แพตช์แล้ว (ไฟล์เดียวกันทั้งใน client/... และ server/GLogic/glogic.rcc) ไปทับ:')
    a('      + <โฟลเดอร์ที่รัน SvrField / SvrAgent / SvrSession ของคุณ>\\Data\\GLogic\\GLogic.rcc')
    a('        (หรือที่ <โฟลเดอร์เซิร์ฟเวอร์>\\data\\glogic\\glogic.rcc ตามโครงสร้างโฟลเดอร์ที่คุณใช้รันเซิร์ฟเวอร์จริง)')
    a('  - เอา glogicserver.rcc ที่แพตช์แล้ว (เดียวกับใน server/GLogicServer/glogicserver.rcc) ไปทับ:')
    a('      + <โฟลเดอร์ที่รันเซิร์ฟเวอร์ของคุณ>\\Data\\GLogicServer\\GLogicServer.rcc (หรือ data\\glogicserver\\glogicserver.rcc)')
    a('      + และสำเนาใน CFG DATABASE GLOGICSERVER/glogicserver/glogicserver.rcc (ถ้าใช้แพ็กนั้นเตรียมไฟล์เซิร์ฟเวอร์)')
    a('  หมายเหตุ: Windows ไม่แยกพิมพ์เล็ก/พิมพ์ใหญ่ของชื่อโฟลเดอร์และชื่อไฟล์ (data หรือ Data, glogic.rcc หรือ GLogic.rcc')
    a('  เป็นไฟล์เดียวกันในโฟลเดอร์เดียวกัน) สิ่งสำคัญคือต้องวางทับไฟล์ที่โปรแกรมเซิร์ฟเวอร์เปิดอ่านจริง')
    a('- หลังคัดลอกครบทุกที่แล้ว ให้เปิดโปรแกรมเซิร์ฟเวอร์และ Client ใหม่ตามปกติของคุณ')
    a('')
    a('ขั้นที่ 3 — (ทางเลือกเสริม) เปลี่ยนชื่อในแถบหัวข้อหน้าต่างเกม (param.ini -> Title) ให้เป็น Ran Online EP3')
    a('- เหตุผลที่ไม่ได้แนบ param.ini แพตช์ไว้ให้แทนเลย: ไฟล์ param.ini เดิมของคุณมีข้อมูลสำคัญของไคลเอนต์')
    a('  (เช่นค่า RCCPassword และ LoginAddress) ซึ่งเราไม่ต้องการเผยแพร่หรือเขียนทับค่าเหล่านั้นจากภายนอก')
    a('  จึงแนบสคริปต์ให้คุณรันบนเครื่องตัวเอง โดยสคริปต์แก้ "เฉพาะบรรทัด Title=" เท่านั้น รหัสผ่านและค่าอื่นๆ')
    a('  คงไว้ทุกไบต์เหมือนเดิม และต้นฉบับถูกสำรองอัตโนมัติเป็น param.ini.bak_ep3 (เก็บไว้เฉพาะในเครื่องคุณ)')
    a('- วิธีรัน (เลือกวิธีใดวิธีหนึ่ง หลังคัดลอกไฟล์ client/ มาวางแล้ว):')
    a('  * วิธีง่ายที่สุด (ไม่ต้องลง Python — ใช้ PowerShell ที่มาพร้อม Windows):')
    a('      ไปที่โฟลเดอร์ Client (ที่มี param.ini กับไฟล์ run_patch_param_title.bat ซึ่งมากับแพตช์ใน client/)')
    a('      แล้วดับเบิลคลิก "run_patch_param_title.bat" ได้เลย รอจนขึ้น SUCCESS แล้วกดปุ่มใดก็ได้เพื่อปิดหน้าต่าง')
    a('  * หรือถ้าคุณใช้ Python: เปิด Command Prompt ในโฟลเดอร์ที่มี param.ini แล้วพิมพ์')
    a('      python patch_param_title.py')
    a('    (ถ้าไฟล์ .py/.ps1 ไม่ได้อยู่ในโฟลเดอร์ Client สามารถลากไฟล์ param.ini มาวางบนไฟล์ .bat ได้เช่นกัน)')
    a('- ผลที่ได้: ค่า Title ใน param.ini จาก "RAN 1000lnw Ep7 New." จะเปลี่ยนเป็น "Ran Online EP3"')
    a('- ข้อควรรู้เรื่อง Launcher / AutoPatch:')
    a('  config.ini ของต้นฉบับมีลิงก์ http://www.ran-1000lnw.com/... (สำหรับประกาศ สมัครสมาชิก itemshop และ patch)')
    a('  ซึ่งเราเก็บไว้เหมือนเดิม 100% ตามที่ตกลงกันไว้ (ไม่ได้ลบหรือเปลี่ยนลิงก์เหล่านั้น) ดังนั้นถ้าคุณเปิดเกมผ่าน')
    a('  launcher/patch.exe ที่มีระบบอัปเดตจากลิงก์นั้น ไฟล์เกมอาจถูกอัปเดตทับจนของที่แพตช์หายได้ แพ็กเกจต้นฉบับ')
    a('  ของคุณมีไฟล์ "เข้าเกมสำรอง.bat" อยู่แล้ว (เนื้อหาเป็น start MiniA.exe /app_run — เปิดเกมโดยตรงไม่ผ่านแพตช์)')
    a('  หากต้องการให้คงไฟล์แพตช์ไว้ แนะนำเข้าเกมด้วยวิธีนั้น หรือจัดการระบบแพตช์ของคุณเองตามความเหมาะสม')
    a('')
    a('')
    a('----------------------------------------------------------------------')
    a('3) รายละเอียดการเปลี่ยนแปลงทั้งหมด (ตรวจสอบและทดสอบกับไฟล์ EP3 ของคุณแล้ว)')
    a('----------------------------------------------------------------------')
    a('')
    a('[A] ชื่อเกม / ชื่อเซิร์ฟเวอร์ = "Ran Online EP3"')
    a('- data/gui/gameextext.xml: เปลี่ยนค่าใน SERVER_NAME ช่อง Index="0" (เดิม "Harajuku") เป็น')
    a('  "Ran Online EP3" (ค่านี้คือชื่อเซิร์ฟเวอร์หลักที่ใช้ในหน้าเลือกเซิร์ฟเวอร์ ID2GAMEEXTEXT("SERVER_NAME"))')
    a('  ส่วน Index 1–9 (ชื่อโดเมนอื่น Harajuku/Shinjuku/Ginza ฯลฯ ที่ไม่ได้ใช้ในชื่อกลุ่มหลัก) และ SERVER_CHANNEL')
    a('  เก็บไว้เหมือนเดิมทั้งหมด')
    a('- config.ini: เปลี่ยน title ภายใต้หัวข้อ [title] (เดิม "RAN-Ep7.5 Online EP7") เป็น "Ran Online EP3"')
    a('  (นี่คือชื่อที่ launcher อ่าน) — ลิงก์ http://www.ran-1000lnw.com/... ทุกลิงก์คงไว้เหมือนเดิมทุกไบต์')
    a('- param.ini: ค่า Title (เดิม "RAN 1000lnw Ep7 New.") เปลี่ยนเป็น "Ran Online EP3" เมื่อคุณรันสคริปต์ในขั้นที่ 3')
    a('- ไม่แตะ MiniA.exe หรือ .exe อื่นใดเลย')
    a('')
    a('[B] เลเวลสูงสุด = 200')
    a('- ไฟล์ default.charclass ภายใน glogic.rcc:')
    a('    wMAX_LEVEL          : 210 -> 200')
    a('    wMAX_EXTREME_LEVEL  : 210 -> 200  (ครอบคลุมอาชีพปืน Extreme ด้วย ไม่ให้ขึ้นเกิน 200 เช่นกัน)')
    a('  (เก็บบรรทัดคอมเมนต์หลังค่าตัวเลขไว้เหมือนเดิม)')
    a('- ใน default.charclass มี wTyrannyLevREQ 200 อยู่เดิมแล้ว ไม่ได้แตะต้อง; ตาราง EXP เดิม')
    a('  (exptable_max.bin / exptable_max_2nd.bin ใน glogic.rcc) เก็บค่าไว้ครบ เพราะในโค้ดตารางนี้เผื่อ')
    a('  ขนาดอาร์เรย์ไว้ถึง MAX_LEVEL=300 และเงื่อนไขการอัปเลเวลในโค้ดอ้างอิงเพดาน wMAX_LEVEL / wMAX_EXTREME_LEVEL')
    a('  ที่เราตั้งเป็น 200 แล้ว จึงไม่ต้องแก้ตาราง EXP ให้มีความเสี่ยง')
    a(f'- ตรวจสอบเลเวลที่ใช้สวมใส่ไอเทมใน item.isf แล้ว: wReqLevelDW สูงสุดในไฟล์ = {st["max_rldw"]} (เท่ากับเพดาน 200 พอดี)')
    a(f'  และ wReqLevelUP สูงสุด = {st["max_rlup"]} จึงไม่มีไอเทมใดบังคับเลเวลเกิน 200 อยู่แล้ว')
    a('- ไม่ได้แตะไฟล์ exptable.charclass ใน glogicserver.rcc (ค่าตารางนั้นเป็นค่า EXP ของมอนสเตอร์ ไม่ใช่เพดานผู้เล่น)')
    a('')
    a('[C] เหลือเฉพาะหินอัปเกรด 4 ชนิด (จากพูลหินคลาสสิก Spec 191)')
    a('ทั้ง 4 ชนิดมี item type (emItemType) = 6 ซึ่งเป็นประเภท "หินเสริม/ตีบวก" ในเกม ได้แก่:')
    ore_desc = {
        (11, 0): 'ใช้ตีบวกอาวุธ ระดับ +1 ถึง +4 (คลิกขวาที่อาวุธ)',
        (11, 1): 'ใช้ตีบวกเสื้อผ้า/ชุด ระดับ +1 ถึง +4',
        (11, 4): 'ใช้ตีบวกอาวุธ ระดับ +1 ถึง +9 (ตั้งแต่ +5 ขึ้นไปมีความเสี่ยงลด/หายตามคลาสสิก)',
        (11, 6): 'ใช้ตีบวกเสื้อผ้า/ชุด ระดับ +1 ถึง +9 (ตั้งแต่ +5 ขึ้นไปมีความเสี่ยงลด/หายตามคลาสสิก)',
    }
    for o6 in [(11,0), (11,1), (11,4), (11,6)]:
        nm = st['allowed_ores_names'].get(str(o6), f'{o6[0]}/{o6[1]}')
        a(f'    - MID {o6[0]}/SID {o6[1]} : {nm}  ->  {ore_desc[o6]}')
    a('  (อ้างอิงคำอธิบาย ID_011_... ใน ItemStrTable.txt ของตัวเกมของคุณโดยตรง)')
    a('')
    a('  สิ่งที่ทำในไฟล์ glogicserver.rcc (ไฟล์ .genitem ทั้งหมด 283 ไฟล์ ไม่ได้แก้แค่ของมอนสเตอร์ที่ดรอปบ่อย):')
    a('  - ใส่ // คอมเมนต์เฉพาะบรรทัด ITEMSPEC (บรรทัดที่มอนสเตอร์ใช้สุ่มพูลหย่อนไอเทม) ของพูลหินต่อไปนี้:')
    a(f'      * Spec 196 (หินต้านธาตุ 10 ชนิดคือ 11/11 ถึง 11/20 เช่น เหล็ก, เหล็กพิเศษ, ผลึกแก้ว, ผลึกแก้วพิเศษ,')
    a(f'        ธาตุโซเดียม, ธาตุเงิน, ผงกระดูก และรุ่นพิเศษ) -> คอมเมนต์ {st["comment_counts_all"].get(196, 0)} บรรทัดใน')
    a(f'        ทั้งชุดไฟล์ (บนไฟล์ที่ผูกกับมอนสเตอร์จริงคอมเมนต์ {st["comment_counts_mob"].get(196, 0)} บรรทัด)')
    a(f'      * Spec 601 (หินตีบวกรุ่นหลัง EP3 ได้แก่ 190/1 ไข่มุก และ 190/2 ทับทิม ซึ่งในเกมใช้ตีบวกได้ตั้งแต่')
    a(f'        +1 ถึง +15) -> คอมเมนต์ {st["comment_counts_all"].get(601, 0)} บรรทัดในชุดไฟล์ทั้งหมด (เป็นไฟล์บอสหลักอย่าง')
    a(f'        tboss, sundoboss, newboss, vega1, vega2, vega3, Cube_lapse_jb รวม {st["comment_counts_mob"].get(601, 0)} บรรทัดใน')
    a(f'        ไฟล์มอนสเตอร์ที่ใช้งานจริง และอีก 2 บรรทัดในไฟล์ตารางอื่นก็ถูกคอมเมนต์ไปด้วยครบจึงหลุดไม่ได้)')
    a(f'  - คงพูล Spec 191 ไว้ครบทุกบรรทัด (มี {st["s191_mob_lines"]} บรรทัดใน {st["s191_mob_files"]} ไฟล์มอนสเตอร์ใช้งานจริง)')
    a('    เพราะพูลนี้มีไอเทมเพียง 4 ชิ้นคือหิน 4 ชนิดข้างต้นพอดี มอนสเตอร์จึงยังดรอปหิน 4 ชนิดนี้ได้ตามปกติ')
    a(f'  - คงพูล Spec 198 ไว้ (มี {st["s198_mob_lines"]} บรรทัดใน {st["s198_mob_files"]} ไฟล์มอนสเตอร์ใช้งานจริง) เพราะพูลนี้หย่อนกล่อง')
    a('    2 กล่องคือ (MID 12/SID 3) "กล่องพลอยแดงชุดใหญ่" และ (MID 12/SID 4) "กล่องขัดเงาอย่างดีชุดใหญ่" ซึ่งเป็นชนิด')
    a('    กล่อง sBox ที่เมื่อเปิดจะให้พลอยแดง (11/4) x6 หรือ น้ำยาขัดเงาอย่างดี (11/6) x6 อยู่แล้ว (เป็นหินในชุด 4 ชนิดนี้)')
    a('  - ไม่ต้องแก้ตารางกล่อง (sBox/srbox) ใน item.isf เลย เพราะได้จำลองตรวจสอบการไล่หย่อนและเปิดกล่องซ้ำแบบลูกโซ่')
    a('    จนครบทุกระดับแล้วว่า กล่องอื่นๆ 29 ชนิดที่มีหินอื่นอยู่ข้างใน ไม่ได้ถูกมอนสเตอร์หย่อนอยู่แล้ว')
    a(f'  - บรรทัด QTITEM (ของกิจกรรมตอบคำถาม Question Item ในโครงสร้าง SQTGENITEM ของโค้ด) ไม่ได้ถูกแตะต้องเลยแม้แต่บรรทัดเดียว')
    a('  - ผลการจำลองครบวงจร (จำลองการสุ่มพูลและเปิดกล่องซ้ำซ้อน โดยรวม ITEMSPEC ของไฟล์ .genitem ที่มอนสเตอร์ 1,098 ตัวอ้างถึง')
    a(f'    ({st["mob_gen_files_n"]} ไฟล์มีจริงใน glogicserver.rcc), บรรทัด ITEMID, ของดรอปตรงใน crow.mnsf ({st["direct_n"]} คู่รหัสไอเทม),')
    a(f'    QTITEM ของมอนสเตอร์ ({st["mob_qt_files_n"]} ไฟล์) และไอเทมที่ออกมาจากกล่องที่มอนสเตอร์หย่อนทั้งแบบสุ่มและแบบการันตี):')
    a('      -> ไอเทมประเภทหินเสริม (emItemType=6) ที่ได้จากมอนสเตอร์เหลือเพียง 4 ชิ้นนี้เท่านั้น: 11/0, 11/1, 11/4, 11/6')
    a('')
    a('  สิ่งที่ทำกับร้านค้า NPC (ไฟล์ .crowsale ภายใน glogic.rcc ซึ่ง Client และ Server ใช้อ่านร้านค้าร่วมกัน):')
    a('  เราสแกนหิน emItemType=6 ในทุกไฟล์ .crowsale (144 ไฟล์ใน glogic.rcc) พบว่าต้นฉบับขายหินอื่นอยู่เพียง 2 ไฟล์:')
    a('  (1) Inven_Helper_3.crowsale (ร้านผู้ช่วยทั่วไป):')
    a('      - เดิมขายหินต้านธาตุ 11/11 ถึง 11/20 จำนวน 10 ช่อง ในตำแหน่งช่องขาย [3,1] ถึง [4,2]')
    a('      - แพตช์เปลี่ยน 10 ช่องนี้ให้ขายหิน 4 ชนิดที่อนุญาตแทน โดยสลับวน (11/0, 11/1, 11/4, 11/6)')
    a('        ทำให้ในร้านนี้มีหิน 11/0 จำนวน 3 ช่อง, 11/1 จำนวน 3 ช่อง, 11/4 จำนวน 2 ช่อง และ 11/6 จำนวน 2 ช่อง')
    a('      - คงตำแหน่งช่องวางขาย [x,y] ของแต่ละบรรทัดไว้เหมือนเดิมทุกช่อง (จึงไม่มีตำแหน่งซ้อนทับ) และคงจำนวน')
    a('        ตัวเลขต่อบรรทัดไว้เหมือนเดิม (13 tokens ต่อรายการ cInventory ตามรูปแบบ SaleInvenLoadFile ในโค้ด)')
    a('      - ข้อดีพิเศษ: จากเดิมไม่มีร้าน NPC ไหนขายหิน 4 ชนิดนี้เลย (0 ร้าน) ตอนนี้จึงมี NPC ขายหินครบทั้ง 4 ชนิด')
    a('  (2) databall3.crowsale (หน้าร้านขายหน้าที่ 3 ในชุด 3 ไฟล์ databall1-3.crowsale ของ NPC รหัสข้อมูล Crow')
    a('        MID 49 / SID 29 ชื่ออ้างอิง CN_049_029 ซึ่งเรียกใช้ไฟล์สคริปต์คุย NPC ชื่อ ballsell.ntk):')
    a('      - เดิมขายหินเสริม emItemType=6 อีก 4 ชิ้น ได้แก่:')
    a('          190/1  ไข่มุก          (ใช้ตีบวกชุดได้ 1-15)')
    a('          190/2  ทับทิม          (ใช้ตีบวกอาวุธได้ 1-15)')
    a('          190/40 ไข่มุกอย่างดี   (คำอธิบายเกมระบุ "สามารถตีบวกติด 100%")')
    a('          190/41 ทับทิมอย่างดี   (คำอธิบายเกมระบุ "สามารถตีบวกติด 100%")')
    a('      - แพตช์ใส่ // คอมเมนต์เฉพาะ 4 บรรทัดนี้ (ในโค้ด loader นับจำนวนรายการขาย dwNUM ด้วย getflagnum("cInventory")')
    a('        อัตโนมัติ จึงลดจำนวนจาก 27 เหลือ 23 รายการอย่างถูกต้อง และทุกรายการที่เหลือยังมีจำนวนพารามิเตอร์เท่ากันเป๊ะ')
    a('        ทุกบรรทัด ไม่มีผลต่อรายการอื่นในร้าน)')
    a('  - ผลรวมหลังแพตช์ (ตรวจสอบทุกไฟล์ .crowsale ใน glogic.rcc ที่แพตช์แล้วจริง):')
    a('      ร้านค้า NPC ขายหินเสริม (emItemType=6) เฉพาะ 4 ชนิดนี้เท่านั้น 100% ไม่มีหินอื่นขายในร้านเลย')
    a('')
    a('  *** แจ้งให้ชัดเจนเรื่องของที่มีคำคล้าย "หิน/ไข่มุก" แต่ "ไม่ใช่หินตีบวก" ซึ่งเรายังเก็บไว้ตามเดิม ***')
    a('  - ในร้าน databall3.crowsale ยังมี "หินผลึกแห่งไดนามิก" (190/24) และ "ตัวยาสีแดง/สีขาวขั้นสุดยอด" ขายอยู่')
    a('    เพราะไอเทมพวกนี้มีคุณสมบัติเป็นวัตถุดิบงานประดิษฐ์/ผสม (emItemType=55) ไม่ใช่หินอัปเกรดตีบวก (emItemType=6)')
    a('    ซึ่งใน ItemStrTable ก็ไม่ใช่หินตีบวกอาวุธ/ชุดโดยตรง')
    a('  - ของดรอปมอนสเตอร์ยังมี "ผงไข่มุก / ผงทับทิม" (Spec 603 ก็ยังดรอปอยู่ — เป็น emItemType=55 ผงสำหรับต้มยา/ผสม')
    a('    ไม่ใช่ไข่มุกตีบวก 190/1 ที่มี emItemType=6) และยังมี "เศษหินแห่งธาตุ" (Spec 192: เศษหินแห่งไฟ/น้ำแข็ง/พิษ/สายฟ้า')
    a('    ซึ่งเป็น emItemType=5 วัตถุดิบใส่ธาตุ/คราฟต์ ไม่ใช่หินอัปเกรด)')
    a('  - หากคุณต้องการให้ตัดวัตถุดิบพวกนี้ (ผงไข่มุก, ผงทับทิม, หรือหินผลึกแห่งไดนามิก ฯลฯ) ออกจากดรอป/ร้านค้าด้วย')
    a('    แจ้งได้เลยว่าต้องการตัดสิ่งไหน เราสามารถจัดให้ได้เพิ่มในรอบถัดไป')
    a('')
    a('[D] อาวุธ ชุด สกิล และพูลหลัง EP3 แบบ 4 อาชีพหลัก')
    a('อาชีพหลัก 4 อาชีพในเกม Ran คือ Fighter (นักหมัด), Arms (นักดาบ), Archer (นักธนู) และ Spirit (นักเวทย์)')
    a('ซึ่งในโค้ดมี bitmask อาชีพที่ใช้ได้ (GLCC_ALL รวมชาย+หญิง) เป็นเลขฐาน 16 เท่ากับ 0x3cf ส่วนอาชีพปืน (Extreme')
    a('ชาย/หญิง ที่เข้ามาภายหลัง) ใช้บิต GLCC_EXTREME ที่เป็นบิต 0x10 และ 0x20 (รวมกันได้ 0x30 หรือ 48 ในฐานสิบ)')
    a('ชุดเกราะ/อาวุธที่ใช้ร่วมได้หลายอาชีพ เช่น 0x71 (= 0x41 Fighter รวมกับ 0x30 Extreme) จึง "ใช้ได้โดย 4 อาชีพหลักด้วย"')
    a('เราจึงไม่ลบของพวกนั้นออกจากพูล สิ่งที่ถูกย้ายออกจากพูลคือ "ไอเทมที่มี dwReqCharClass ไม่มีบิตของ 4 อาชีพหลักเลย"')
    a('(กล่าวคือ (dwReqCharClass & 0x3cf) == 0 ซึ่งตรวจพบว่ามีค่าเป็น 0x30 คืออาชีพปืนใช้ได้เพียงอย่างเดียวทั้งหมด)')
    a('')
    a('  1. การย้ายเลขพูลดรอป (dwSpecID) ในไฟล์ item.isf (ภายใน glogic.rcc):')
    a(f'     - ย้ายไอเทมที่ใช้ได้เฉพาะอาชีพปืนและมีพูลดรอปอยู่เดิม (dwSpecID > 0) จำนวนรวม {st["moved_total"]} ชิ้น')
    a(f'       ไปไว้ที่พูลหมายเลข {st["park_pool"]} (เลขพูลนี้ว่างเปล่าใน item.isf ตั้งแต่ต้น และไม่มีไฟล์ .genitem ใดใน 283 ไฟล์')
    a('       อ้างถึงด้วย ITEMSPEC 1900 เลย จึงไม่มีมอนสเตอร์ตัวไหนสุ่มได้ และไม่ปรากฏในรายการดรอปของมอนสเตอร์ในหน้าต่างดรอปพรีวิวเพราะโค้ดพรีวิวใช้พูลเดียวกัน)')
    a(f'         - อุปกรณ์สวมใส่/อาวุธ/ชุด ประเภท emItemType=0 : {st["moved_equip"]} ชิ้น (รวมถึงอาวุธปืนกลุ่มปืนสไนเปอร์/ปืนคู่/ปืนไฟฟ้า')
    a('           MID 230-234, อาวุธสายปืนรุ่น MID 159 ที่ล็อกใช้เฉพาะ 0x30, ชุด/ส่วนประกอบชุดที่ล็อกสายปืนใน MID 226-229 ฯลฯ')
    a('           และส่วนชุดของปืน 4 ชิ้นใน Spec 599 หรือในชุดหิน Spec 464/465 เป็นต้น)')
    a(f'         - คัมภีร์สกิลของอาชีพปืน ประเภท emItemType=3 (คัมภีร์สกิลยิง/ปืนทั้งหมดที่มี rcc=0x30): {st["moved_skillbook"]} ชิ้น')
    a('           (ย้ายออกจากพูลคัมภีร์ร่วม 171-175 และ 177-178 ทำให้พูลเหล่านั้นเหลือเฉพาะคัมภีร์สกิล 4 อาชีพหลักเท่านั้น')
    a('            และเรา "ไม่ได้คอมเมนต์" พูล 171-178 เพราะในพูลนี้ยังมีคัมภีร์ 4 อาชีพหลักอยู่และยังอยากให้ดรอปตามเดิม)')
    a(f'         - ระเบิดทิ้งที่ล็อกใช้ได้เฉพาะอาชีพปืน ประเภท emItemType=57 (ชื่อในเกมระเบิดนิวตรอน ฯลฯ มี rcc=0x30')
    a(f'           ซึ่งใช้ได้เฉพาะปืน ไม่ใช่ระเบิดที่ 4 อาชีพใช้): {st["moved_grenade"]} ชิ้น ที่เดิมแฝงอยู่ในพูลอาวุธเริ่มต้น Spec 17')
    a('           (1 ชิ้น) และ Spec 20 (15 ชิ้น) ย้ายออกแล้ว พูลอาวุธเริ่มต้นเหล่านี้จึงสะอาดและมีแต่ของ 4 อาชีพหลัก')
    a('     - ไอเทมสายปืนที่ไม่มีพูลอยู่แล้ว (dwSpecID = 0 อยู่เดิม เช่น ชุดผู้พิทักษ์ 5 วัน บางชิ้น หรือป้ายแบ่งหมวดคำภีร์')
    a('       ไม่ได้ถูกแตะต้องใน item.isf เพราะไม่ได้อยู่ในพูลให้มอนสเตอร์สุ่มอยู่แล้ว')
    a('     - พูลเดิม (dwSpecID เดิมใน item.isf) ที่มีการย้ายของปืนออกบางส่วนได้แก่:')
    mp = [str(kv[0]) for kv in st['moved_from_pools_sorted']]
    a('       ' + ', '.join(mp))
    a('       สิ่งที่สำคัญ: ไอเทมของ 4 อาชีพหลักที่อยู่รวมในพูลเหล่านั้น (เช่น Spec 68-74, 88, 449-465, 470, 599')
    a('       และคัมภีร์สกิลใน 171-178) เรา "เก็บ dwSpecID เดิมไว้ให้หมดทุกชิ้น" จึงยังดรอปของ 4 อาชีพต่อไปได้ และ')
    a('       ผลตรวจยืนยันว่าในพูลที่ยังใช้งานอยู่เหลือไอเทมที่ใช้ได้เฉพาะปืน (rcc=0x30) เท่ากับ 0 ชิ้น')
    a('')
    a('  2. บรรทัด ITEMSPEC ที่ใส่ // คอมเมนต์ในไฟล์ .genitem (ภายใน glogicserver.rcc):')
    a(f'     เราคอมเมนต์รวมทั้งสิ้น {sum(st["comment_counts_all"].values())} บรรทัด กระจายอยู่ใน {st["touched_gen_files"]} ไฟล์จากทั้งหมด 283 ไฟล์ .genitem')
    a('     (กล่าวคือทำทั้งในชุด 154 ไฟล์ที่มอนสเตอร์ผูกไว้ด้วย และไฟล์ที่เหลืออีก 129 ไฟล์ใน glogicserver.rcc เผื่อมี')
    a('      การเรียกใช้ในกิจกรรมอื่น ของในพูลยังคงอยู่ใน item.isf ไม่ได้ลบทิ้ง)')
    a('     แยกตามพูล (ตัวเลขคือจำนวนบรรทัดที่ถูกใส่ // ทั้งในชุด 283 ไฟล์ และในวงเล็บคือบนชุด 154 ไฟล์ที่มอนสเตอร์ใช้จริง):')
    for sp_s, cnt_all in sorted(st['comment_counts_all'].items(), key=lambda x: int(x[0])):
        sp = int(sp_s)
        cm = st['comment_counts_mob'].get(sp_s, st['comment_counts_mob'].get(sp, 0))
        a(f'       - ITEMSPEC {sp:<4} : {cnt_all} บรรทัด (บนไฟล์มอนสเตอร์ใช้ {cm} บรรทัด)')
    a('')
    a('     รายละเอียดพูลอาวุธหลัง EP3 / Faint ที่ตัดออกจากการดรอป (แจ้งชัดเจนเผื่อคุณอยากเก็บบางชุดคืน):')
    for sp in sorted([100, 475, 481, 482, 602, 610, 611, 616, 617]):
        d = st['cut_pool_details'][sp]
        samp = ', '.join(d['sample_kept_names'])
        a(f'     * Spec {sp}: พูลนี้เดิมมี {d["total"]} ชิ้น (ย้ายของที่ใช้เฉพาะปืนออก {d["moved_extreme"]} ชิ้น)')
        a(f'         คอมเมนต์ ITEMSPEC ไม่ให้สุ่มจากพูลนี้แล้ว (ไอเทมในพูลนี้ที่ 4 อาชีพหลักใช้ได้/ไม่ใช่ของเฉพาะปืน มี {d["kept_in_isf_unrolled"]} ชิ้น เก็บ dwSpecID เดิมไว้ใน item.isf แต่ไม่ให้มอนสเตอร์สุ่มออกมาจากพูลนี้)')
        samp_txt = samp if samp else '(พูลนี้มีแต่ไอเทมที่ 4 อาชีพหลักใช้ไม่ได้ตั้งแต่เดิม)'
        a(f'         ตัวอย่างชื่อของในพูลนี้: {samp_txt}')
    a('     หมายเหตุการเลือกตัดเริ่มต้น (ทำตามที่แจ้งไว้ก่อนหน้า):')
    a('       - เราตัดพูล 475 และ 602 ทั้งพูลจากดรอปมอนสเตอร์ แม้ว่าของบางชิ้นในพูลจะใช้ได้โดย 4 อาชีพหลัก')
    a('         เพราะเป็นพูลอาวุธรุ่นใหม่หลัง EP3 ที่มีชื่อรุ่นเช่น "ดาบกระชากวิญญาณ (ธาตุไฟ)" และ "สนับพิฆาต (ไฟรุนแรง)"')
    a('         ที่ปนอยู่กับของอาชีพปืนอยู่ในพูลเดียวกัน')
    a('       - Spec 100 ก็ถูกตัดไปพร้อมกลุ่ม Faint ด้วย เนื่องจากเป็นชุดอาวุธ 11 ชิ้นชื่อติดคำว่า "(ธาตุ Faint)" ทั้งพูล')
    a('       - อีกสามพูล 616 และ 617 เป็นชุด "Faint แดง", "Faint สายฟ้า", "แสงทอง" และ 611 เป็นชุด "(Updated)" ของ 4 อาชีพ')
    a('       - หากคุณอยากให้คืน Spec 100 หรือคืนเฉพาะชิ้น 4 อาชีพของพูล 475/602 หรืออยากให้ของ Updated ยังดรอป บอกได้เลยครับ')
    a('         (กลับคืนได้ง่ายมากเพียงไม่ใส่ // ในบรรทัด ITEMSPEC ของพูลนั้น โดยไม่ต้องแตะ dwSpecID ของของ 4 อาชีพ)')
    a('')
    a('  3. พูลของคลาสสิกและชุดเกราะ 4 อาชีพที่ "ยังดรอปตามเดิม" และผ่านการย้ายของปืนออกจนสะอาดแล้ว:')
    a('     - ยาน้ำยา, ลูกธนู, แหวน/สร้อย และอาวุธคลาสสิกต่ำกว่าชุด Faint ยังดรอปตามเดิมจากพูลเดิมของตัวเกม')
    a('     - พูลอาวุธคลาสสิกของ 4 อาชีพที่ยังเปิดให้ดรอปจากมอนสเตอร์ (ไม่มีของที่ใช้ได้เฉพาะปืนอยู่ในพูลแล้ว):')
    for sp in [89, 91, 92, 93, 94, 95, 540, 550]:
        kd = st['kept_pool_details'][sp]
        a(f'       * Spec {sp}: เหลือของในพูล {kd["after_n"]} ชิ้น (wReqLevelDW สูงสุดในพูล = {kd["rldw_max"]},')
        a(f'           ยังมีบรรทัด ITEMSPEC ที่มอนสเตอร์ใช้ {kd.get("mob_lines", "-")} บรรทัด) ตัวอย่างชื่อ: ' + ', '.join(kd['sample_names'][:3]))
    a('     หมายเหตุชื่อไอเทม: ในต้นฉบับแพ็กเกจนี้ผู้แปล ItemStrTable.txt แปลคำว่า Gauntlet (ซึ่งเป็นอาวุธสายหมัด Gauntlet)')
    a('     เป็นคำว่า ถุงมือ จึงอาจเห็นชื่อ เช่น ถุงมือเขาสัตว์เวทย์ ในรายการอาวุธ ทั้งที่จริงเป็นชื่อใน ItemStrTable เดิม')
    a('     ของตัวเกม (เราไม่ได้เปลี่ยนชื่อไอเทม) ส่วนคุณสมบัติว่าใช้ได้กับอาชีพไหนเราตรวจจากค่า dwReqCharClass จริง')
    a('     - พูลชุดเกราะ/ชิ้นส่วนชุดเกราะคลาสสิกของ 4 อาชีพ (rcc 0x71/0xb2/0x134/0x238 ซึ่ง 4 อาชีพหลักใช้ได้ ไม่ใช่ของเฉพาะปืน)')
    a('       ที่ยังมีบรรทัด ITEMSPEC ให้มอนสเตอร์สุ่มอยู่จริง (ตัวเลขตรวจสอบจากไฟล์หลังแพตช์):')
    for grp_label, sps in [('ชุดเกราะคลาสสิก C/B Level, ชุดเหล็ก และชุดหิน (Spec 417-427)', list(range(417, 428))),
                           ('ชุดเกราะรุ่น (updated) / (Power) ของ 4 อาชีพ (Spec 457-466 หลังย้ายส่วนที่ใช้เฉพาะปืนออก)', list(range(457, 467)))]:
        a('       - ' + grp_label + ':')
        parts = []
        for sp in sps:
            kd = st['kept_pool_details'][sp]
            parts.append(f'{sp} ({kd["after_n"]} ชิ้น, ITEMSPEC มอนสเตอร์ {kd.get("mob_lines", "-")} บรรทัด, wReqLevelDW สูงสุด {kd["rldw_max"]})')
        a('         ' + ', '.join(parts))
    a('')
    a('  *** รายการชุดเกราะระดับสูง (ใกล้ lv200) ที่เรา "ยังเก็บไว้ให้ดรอป" ตามค่าเริ่มต้นที่ตกลงไว้ ***')
    a('      อ่านจุดนี้ให้ครบเพื่อพิจารณาว่าตรงใจคุณไหม (ถ้าอยากตัดออกจากดรอปด้วยบอกได้เลย):')
    a(f'      - Spec 468: ยังคงดรอป (มี ITEMSPEC 468 บนไฟล์มอนสเตอร์ {st["kept_pool_details"][468].get("mob_lines", "-")} บรรทัด) -> มี 32 ชิ้น ชุด lv195-197 (เสื้อ/กางเกง รุ่น เสริมใยเหล็ก, ไฟเบอร์,')
    a('        เกราะคริสตัล, ใยไหม รุ่น A และ B ของ 4 อาชีพหลัก ไม่ใช่ของสายปืนและไม่ใช่ Faint เป็นชุดต่อยอดสูงสุดชุดหนึ่งก่อนถึงเลเวล 200)')
    a(f'      - Spec 470: ยังดรอปอยู่ (ITEMSPEC 470 บนไฟล์มอนสเตอร์ {st["kept_pool_details"][470].get("mob_lines", "-")} บรรทัด) -> เดิม 16 ชิ้น ย้ายปืนออก 12 เหลือ 4 ชิ้นของ 4 อาชีพ')
    a('        ได้แก่ เสื้อใยไหม A, เสื้อไฟเบอร์ A, เสื้อเกราะคริสตัล A, เสื้อเสริมใยเหล็ก A ระดับใช้ lv195')
    a(f'      - Spec 599: ยังดรอปอยู่ (ตรวจพบบรรทัด ITEMSPEC 599 บนไฟล์มอนสเตอร์ {st["kept_pool_details"][599].get("mob_lines", "-")} บรรทัด) -> เดิมมี 23 ชิ้น ย้ายชุด')
    a('        "Nano A (Perfect)" ของสายปืนออก 4 ชิ้น เหลือ 19 ชิ้นคือ ชุดเกราะของ 4 อาชีพหลัก 16 ชิ้นระดับเลเวลใช้')
    a('        สูงสุดของเกมคือ lv200 ("... D" เช่น เสื้อเสริมใยเหล็ก D, กางเกงเสริมใยเหล็ก D, รองเท้าเสริมใยเหล็ก D ฯลฯ')
    a('        มีให้ 4 อาชีพหลักละชุด) บวกกับไอเทมตัวอักษร R, A, N อีก 3 ชิ้น (emItemType=5 ไอเทมโปรโมชั่น/สะสมตัวอักษร)')
    a('        ซึ่งเราเก็บ dwSpecID และการสุ่มของ Spec 599 ไว้ หากคุณไม่ต้องการให้ชุด lv200 D หรือตัวอักษร R,A,N ดรอปจากมอนสเตอร์')
    a('        บอกได้เลย เราสามารถตัด Spec 599 ออกจาก .genitem ได้ทันที')
    a('      - นอกจากนี้ ในไฟล์ .genitem มีพูลเปล่า (pool ไม่มีไอเทมใน item.isf ตั้งแต่ต้นฉบับ เช่น Spec 605, 26 ฯลฯ)')
    a('        ที่ยังมีบรรทัด ITEMSPEC ค้างไว้ในไฟล์ต้นฉบับ ซึ่งในโค้ดของเกมเมื่อพูลไม่มีไอเทม ฟังก์ชันสุ่มจะคืนค่าไอเทมว่าง')
    a('        (ไม่เกิดดรอป) เราเก็บสถานะนี้ไว้เหมือนเดิมและไม่ไปยุ่งกับน้ำหนักการสุ่มที่เหลือ เพื่อให้สัดส่วนการดรอป')
    a('        ของของคลาสสิกอื่นๆ ใกล้เคียงต้นฉบับที่สุด')
    a('')
    a('  *** ขอบเขตของคำว่า "4 อาชีพหลัก" ในแพตช์นี้ (แจ้งให้ทราบตรงไปตรงมา) ***')
    a('  1. แพตช์นี้ตัด "ของและสกิลเฉพาะอาชีพปืน" ออกจากดรอปมอนสเตอร์ครบถ้วนแล้ว (ตรวจจำลองแล้วได้ 0 ชิ้นในการดรอป')
    a('     มอนสเตอร์ รวมไปถึงกล่องที่มอนสเตอร์ดรอปและของดรอปตรงตามข้อมูลใน crow.mnsf)')
    a('  2. แพตช์นี้ "ไม่ได้ปิดปุ่มเลือกสร้างอาชีพปืน (Extreme)" ในหน้าสร้างตัวละคร เพราะปุ่มและ UI สร้างตัวละครถูก')
    a('     กำหนดไว้ในตัวไคลเอนต์ (.exe) ซึ่งเราไม่แตะต้องตามที่ตกลงกันไว้')
    a('  3. ร้าน NPC ที่ขายอาวุธปืนโดยเฉพาะ (Gunnerguns.crowsale), ร้านคัมภีร์สกิลปืน (GunnerSkill2.crowsale)')
    a('     หรือร้านของดาต้าบอลล์ (databall1.crowsale, databall2.crowsale): เราแก้เฉพาะส่วน "หินเสริม" ในร้าน')
    a('     ให้เหลือแค่ 4 ชนิด (ซึ่งไปเปลี่ยนใน Inven_Helper_3.crowsale และ databall3.crowsale เท่านั้น) ส่วนอาวุธปืน')
    a('     หรือคัมภีร์ปืนที่ตั้งขายอยู่เดิมในร้านขายปืนเฉพาะนั้น เรายังคงไว้ตามต้นฉบับ หากคุณต้องการให้ปิดร้านปืน')
    a('     หรือเอาของปืนออกจากร้านเหล่านี้ด้วย แจ้งได้เลยครับ')
    a('  4. ไอเทมสายปืนที่ผู้เล่นถืออยู่แล้ว, คำสั่ง GM สร้างไอเทม, ของใน Cash shop (ตารางฐานข้อมูล RanShop ไม่ใช่ไฟล์ .rcc),')
    a('     รางวัลเควสต์ (quest.rcc/npctalk) และสูตรผสมของใน ItemMix.ini — ไม่ได้ถูกแก้ไขในชุดแพตช์นี้ เพราะเราแก้ตรง')
    a('     ดรอปมอนสเตอร์และร้านค้า NPC ตามเป้าหมายหลักที่ตกลงไว้ (และจะไม่ลบข้อมูลของคนเล่นที่มีอยู่)')
    a('')
    a('')
    a('----------------------------------------------------------------------')
    a('4) สรุปเชิงพิสูจน์ (ค่าที่ตรวจสอบด้วยสคริปต์ก่อนส่งมอบจริง)')
    a('----------------------------------------------------------------------')
    a(f'- จำนวนเรคคอร์ดไอเทมใน item.isf: เดิม 10,405 ชิ้น -> หลังแพตช์ {st["items_total"]} ชิ้น (เท่ากันเป๊ะ, (MID,SID) ไม่ซ้ำครบ 10,405 คู่)')
    a(f'- ขนาดไบต์ของ item.isf เมื่อเข้ารหัสกลับ: เท่าเดิมทุกไบต์ และตรวจเฉพาะตำแหน่ง dwSpecID ของ {st["moved_total"]} ชิ้นที่ตั้งใจย้ายเท่านั้นที่เปลี่ยน')
    a('- ไฟล์ที่แก้ไขใน glogic.rcc มี 4 ไฟล์ย่อยใน ZIP เท่านั้น ได้แก่ item.isf, default.charclass,')
    a('  Inven_Helper_3.crowsale และ databall3.crowsale — ไฟล์ย่อยอีกทั้งหมดใน glogic.rcc เหมือนไบต์เดิม 100%')
    a('- ใน glogicserver.rcc: มี entry ทั้งหมด 337 รายการ (ในนั้นเป็นไฟล์ .genitem 283 ไฟล์) ไฟล์ .genitem ที่ไม่มีบรรทัด')
    a('  ต้องคอมเมนต์ยังคงไบต์เดิม 100% และทุกไฟล์ .genitem คงเวอร์ชันการเข้ารหัสเดิมของตัวมันเอง')
    a(f'  (รวมไฟล์ที่ใช้รหัสเวอร์ชัน 4 จำนวน {st["ver_counts"].get("4", 0)} ไฟล์ และเวอร์ชัน 5 จำนวน {st["ver_counts"].get("5", 0)} ไฟล์ ตรวจยืนยันรหัสกลับได้ตรงกันเป๊ะ)')
    a('- ตรวจข้อจำกัดของ gltexfile ในเกม (EMGSPEC สูงสุด 30 รายการต่อไฟล์ .genitem รวม ITEMSPEC + ITEMID และทุกบรรทัด')
    a('  ITEMSPEC ที่เหลืออยู่ต้องมีจำนวน token ถูกต้องตาม validflag = 3 ชิ้น) แล้วว่าผ่านครบทุกไฟล์ ไม่มีไฟล์ไหน overflow')
    a(f'- ค่า MD5 เดิมของ glogic.rcc (ต้นฉบับ):      {st["md5_orig_glogic"]}')
    a(f'- ค่า MD5 ใหม่ของ glogic.rcc (แพตช์แล้ว):   {st["md5_new_glogic"]}')
    a(f'- ค่า MD5 เดิมของ glogicserver.rcc (ต้นฉบับ): {st["md5_orig_gs"]}')
    a(f'- ค่า MD5 ใหม่ของ glogicserver.rcc (แพตช์แล้ว): {st["md5_new_gs"]}')
    a('  (ใช้ตรวจเทียบได้ด้วยโปรแกรม WinMD5 หรือ certutil ใน Windows: certutil -hashfile <ไฟล์> MD5)')
    a('')
    a('----------------------------------------------------------------------')
    a('5) การย้อนกลับ (Rollback) และการขอปรับแต่งเพิ่มเติม')
    a('----------------------------------------------------------------------')
    a('- ถ้าเก็บสำรอง 4 ไฟล์ Client และไฟล์ Server เดิมตามขั้นตอนข้อ 2 ไว้ เพียงนำไฟล์สำรองกลับไปวางคืนที่เดิม')
    a('  และเปิดเซิร์ฟเวอร์/เกมใหม่ ก็กลับเป็นของเดิมได้ 100% (ไม่มีการลบหรือเปลี่ยนโครงสร้างฐานข้อมูล SQL ใดๆ ทั้งสิ้น)')
    a('- ถ้าต้องการกลับคืนสิ่งที่ไม่ได้คอมเมนต์ใน .genitem ด้วยตัวเองขั้นสูง สามารถแก้ไฟล์ต้นฉบับได้โดยลบ //')
    a('  หน้าบรรทัด ITEMSPEC ที่เราคอมเมนต์ไว้ (เราคอมเมนต์โดยการแปะ // ไว้หน้าสุดของบรรทัดเดิมเท่านั้น ไม่ได้ลบโค้ดบรรทัดนั้นทิ้ง)')
    a('- ถ้าอยากให้ปรับต่อ เช่น ตัด Spec 599 (ชุด lv200 D + ตัวอักษร R,A,N), ตัด Spec 468/470 (ชุด lv195-197),')
    a('  คืน Spec 100 หรือของ 4 อาชีพใน Spec 475/602, ตัดของปืนออกจากร้าน Gunnerguns ด้วย หรือปิดตัวเลือกสร้างอาชีพปืน')
    a('  (ข้อสุดท้ายต้องแก้ฝั่ง client/UI ซึ่งตอนนี้เราไม่ได้แตะ .exe) ส่งข้อความมาได้เลยครับ จะทำชุดแพตช์รุ่นปรับให้ใหม่ครับ')
    a('')
    text = '\n'.join(L)
    # Normalize to CRLF with UTF-8 BOM for clean viewing in Windows Notepad (older Win7/2008R2 Notepad needs CRLF & BOM).
    return (text.replace('\n', '\r\n') + '\r\n').encode('utf-8-sig')


def package_outputs(files_out, st, out_dir, extra_kept_stats=None):
    from pathlib import Path
    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    readme_bytes = build_readme_text(st)

    # Sanity check standalone tools syntax & equivalence with build_patches self-test result on param (done by caller too)
    ns_py = {'__name__': '_ep3_param_tool_check_'}
    exec(compile(PATCH_PARAM_PY_SRC, 'patch_param_title.py', 'exec'), ns_py)

    zip_path = out_p / 'Ran_Online_EP3_Patch.zip'
    with zipfile.ZipFile(str(zip_path), 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
        zout.writestr('README_EP3.txt', readme_bytes)
        # client/
        zout.writestr('client/data/glogic/glogic.rcc', files_out['glogic.rcc'])
        zout.writestr('client/data/glogicserver/glogicserver.rcc', files_out['glogicserver.rcc'])
        zout.writestr('client/data/gui/gameextext.xml', files_out['gameextext.xml'])
        zout.writestr('client/config.ini', files_out['config.ini'])
        crlf = lambda s: ('\r\n'.join(s.splitlines()) + '\r\n')
        zout.writestr('client/patch_param_title.py', crlf(PATCH_PARAM_PY_SRC).encode('ascii'))
        zout.writestr('client/patch_param_title.ps1', crlf(PATCH_PARAM_PS1_SRC).encode('ascii'))
        zout.writestr('client/run_patch_param_title.bat', crlf(RUN_PARAM_BAT_SRC).encode('ascii'))
        # server/ (mirrors of the exact same patched .rcc bytes for easy copying)
        zout.writestr('server/GLogic/glogic.rcc', files_out['glogic.rcc'])
        zout.writestr('server/GLogicServer/glogicserver.rcc', files_out['glogicserver.rcc'])

    readme_loose = out_p / 'README_ติดตั้งแพตช์.txt'
    readme_loose.write_bytes(readme_bytes)

    for p in [zip_path, readme_loose]:
        sz = p.stat().st_size
        assert 0 < sz <= 45 * 1024 * 1024, ('deliverable size bad', str(p), sz)
        print(f'Wrote deliverable {p} ({sz} bytes)', flush=True)

    # Re-open produced zip and verify its contents & that param.ini is NOT inside it anywhere
    zc = zipfile.ZipFile(str(zip_path), 'r')
    for n in zc.namelist():
        assert not n.lower().endswith('param.ini'), ('param.ini must never be shipped', n)
    assert zc.read('client/data/glogic/glogic.rcc') == files_out['glogic.rcc']
    assert zc.read('client/data/glogicserver/glogicserver.rcc') == files_out['glogicserver.rcc']
    assert zc.read('client/data/gui/gameextext.xml') == files_out['gameextext.xml']
    assert zc.read('client/config.ini') == files_out['config.ini']
    assert zc.read('server/GLogic/glogic.rcc') == files_out['glogic.rcc']
    assert zc.read('server/GLogicServer/glogicserver.rcc') == files_out['glogicserver.rcc']
    zc.close()
    for fp in out_p.iterdir():
        if fp.is_file():
            assert fp.name.lower() not in ('param.ini', 'option.ini'), ('forbidden file in out dir', fp)
            assert fp.stat().st_size <= 45 * 1024 * 1024


def extract_client_files_from_ep3(ep3_rar_path):
    import subprocess
    import tempfile
    import shutil
    from pathlib import Path

    ep3 = str(ep3_rar_path)
    unrar_bin = shutil.which('unrar') or '/usr/bin/unrar'
    print('Listing members of EP3.rar with:', unrar_bin, flush=True)
    lr = subprocess.run([unrar_bin, 'lb', ep3], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    assert lr.returncode == 0, ('unrar lb failed', lr.stderr[:500])
    names = lr.stdout.decode('utf-8', errors='replace').splitlines()
    norm_names = [n.strip() for n in names if n.strip()]
    # Locate inner client zip (Ran/Ran Online.zip)
    candidates = []
    for m in norm_names:
        mn = m.replace('\\', '/')
        low = mn.lower().strip('/')
        if low == 'ran/ran online.zip' or low.endswith('/ran online.zip') or low == 'ran online.zip':
            candidates.append((len(mn), m, mn))
    assert candidates, 'Ran Online.zip not found in EP3.rar member list (sample: %s)' % str(norm_names[:20])
    candidates.sort()
    member_name = candidates[0][1]
    member_norm = candidates[0][2]
    print('Extracting ONLY inner member:', member_name, flush=True)

    work_dir = tempfile.mkdtemp(prefix='ep3patch_')
    try:
        r = subprocess.run([unrar_bin, 'x', '-o+', '-y', ep3, member_name, work_dir + os.sep],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800)
        if r.returncode != 0:
            raise RuntimeError('unrar x failed rc=%d stderr=%s' % (r.returncode, r.stderr[:1000].decode('utf-8', 'replace')))
        # find inner zip
        found = None
        for root, dirs, files in os.walk(work_dir):
            for f in files:
                if f.lower() == 'ran online.zip':
                    found = os.path.join(root, f)
                    break
            if found:
                break
        assert found and os.path.getsize(found) > 100 * 1024 * 1024, ('inner zip not found or too small', found)

        want_rel = [
            'data/glogic/glogic.rcc',
            'data/glogicserver/glogicserver.rcc',
            'data/gui/gameextext.xml',
            'config.ini',
            'param.ini',  # used ONLY in memory to self-test patch_param_title_bytes; never written to disk or output
        ]
        client_files = {}
        with zipfile.ZipFile(found, 'r') as zin:
            low_map = {}
            for info in zin.infolist():
                low_map[info.filename.replace('\\', '/').lower()] = info.filename
            for wr in want_rel:
                real = low_map.get(wr.lower())
                assert real is not None, ('missing inner client member', wr, 'sample keys:', list(low_map.keys())[:20])
                client_files[wr] = zin.read(real)
                print(f'Read inner client member {real} ({len(client_files[wr])} bytes)', flush=True)
        return client_files
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def main():
    import shutil
    from pathlib import Path
    out_dir = '/tmp/out'
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    cache_ep3 = Path('/tmp/ep3-cache/EP3.rar')
    ep3_path = cache_ep3
    expected_size = 1854539223
    if (not cache_ep3.exists()) or cache_ep3.stat().st_size != expected_size:
        # Fallback download ONLY on the GitHub Actions runner (never locally)
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            cache_ep3.parent.mkdir(parents=True, exist_ok=True)
            venv_gdown = '/tmp/venv/bin/gdown'
            dl_url = 'https://drive.google.com/uc?id=11svGpon4LQqsXknQ9BnnR0Urn-5mUYOu'
            if os.path.exists(venv_gdown):
                subprocess.run([venv_gdown, dl_url, '-O', str(cache_ep3)], check=True, timeout=1800)
            else:
                subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'gdown'], check=True)
                subprocess.run([sys.executable, '-m', 'gdown', dl_url, '-O', str(cache_ep3)], check=True, timeout=1800)
            ep3_path = cache_ep3
        else:
            raise RuntimeError('EP3.rar cache missing and GITHUB_ACTIONS is not true (will not download to local sandbox).')
    else:
        print(f'Using cached EP3.rar at {ep3_path} ({ep3_path.stat().st_size} bytes)', flush=True)

    cf = extract_client_files_from_ep3(str(ep3_path))
    return run_build_and_package(cf, out_dir)


def run_build_and_package(client_files, out_dir):
    # Enrich kept pool details (417-427, 457-466) so README table has numbers for them too.
    files_out, st, logs = build_patches(client_files)

    # Also compute kept_pool_details for 417-427 & 457-466 directly from patched item.isf:
    zg_tmp = zipfile.ZipFile(io.BytesIO(files_out['glogic.rcc']))
    body_tmp = ccrypt_dec(zg_tmp.read('item.isf'))[132:].translate(DEC_T)
    items_tmp = parse_isf_records(body_tmp)
    imap2 = {}
    for n in zg_tmp.namelist():
        if n.lower() == 'itemstrtable.txt':
            _, txt = dec_rcc_text(zg_tmp.read(n))
            for ln in txt.decode('cp874', errors='replace').splitlines():
                parts = ln.strip().split('\t')
                if len(parts) >= 2 and parts[0].strip():
                    imap2[parts[0].strip()] = parts[1].strip()
    # need strkeys -> read quickly via parse_isf_names_and_mids
    key_list = parse_isf_names_and_mids(body_tmp)
    nid_name2 = {}
    for (m, s, sk) in key_list:
        nid_name2.setdefault((m, s), imap2.get(sk, sk) or f'{m}/{s}')
    kp = {}
    for it in items_tmp:
        sp = it['spec']
        if 0 < sp < 2048:
            kp.setdefault(sp, []).append((it['mid'], it['sid'], it['rldw']))
    for sp in list(range(417, 428)) + list(range(457, 467)):
        ks = kp.get(sp, [])
        st['kept_pool_details'][sp] = {
            'after_n': len(ks),
            'rldw_min': min((x[2] for x in ks), default=0),
            'rldw_max': max((x[2] for x in ks), default=0),
            'sample_names': [nid_name2.get((x[0], x[1]), str((x[0], x[1]))) for x in ks[:4]],
        }
    # Compute active ITEMSPEC line counts on mob-used files from patched glogicserver.rcc
    zgs_tmp = zipfile.ZipFile(io.BytesIO(files_out['glogicserver.rcc']))
    _, mob_gen_tmp, _, _ = walk_crows(zg_tmp.read('crow.mnsf'))
    gen_low_tmp = {n.lower(): n for n in zgs_tmp.namelist() if n.lower().endswith('.genitem')}
    mob_real_tmp = sorted(set(gen_low_tmp[f] for f in mob_gen_tmp if f in gen_low_tmp))
    watch_sp = set(list(range(417, 428)) + list(range(457, 467)) + [89, 91, 92, 93, 94, 95, 540, 550, 468, 470, 599])
    ml_cnt = {sp: 0 for sp in watch_sp}
    for en in mob_real_tmp:
        _, p_tmp = dec_rcc_text(zgs_tmp.read(en))
        for line in gltex_lines(p_tmp):
            t = gen_toks(line)
            if t and t[0] == b'ITEMSPEC' and len(t) == 3 and t[1].isdigit():
                sp_i = int(t[1])
                if sp_i in ml_cnt:
                    ml_cnt[sp_i] += 1
    for sp, cnt_l in ml_cnt.items():
        if sp not in st['kept_pool_details']:
            st['kept_pool_details'][sp] = {'after_n': 0, 'rldw_min': 0, 'rldw_max': 0, 'sample_names': []}
        st['kept_pool_details'][sp]['mob_lines'] = cnt_l
    for sp in watch_sp:
        assert ml_cnt[sp] > 0, ('expected mob drops for kept pool', sp, ml_cnt[sp])
    # Also verify mob_lines for Spec 599 matches README ('1 บรรทัด') dynamically used in f-string (no hardcoded wrong number).

    # Self-test the EXACT shipped patch_param_title.py source in memory against build_patches's verified patcher
    ns_tool = {'__name__': '_ep3_shipped_param_tool_'}
    exec(compile(PATCH_PARAM_PY_SRC, 'patch_param_title.py', 'exec'), ns_tool)
    if client_files.get('param.ini'):
        shipped_t = ns_tool['patch_param_title_bytes'](client_files['param.ini'])
        core_t = patch_param_title_bytes(client_files['param.ini'])
        assert shipped_t == core_t, 'shipped param patcher differs from core patcher!'
        assert len(shipped_t) % 16 == 4
        print('Standalone patch_param_title.py self-test (in-memory) PASSED and equals core patcher byte-for-byte.', flush=True)

    package_outputs(files_out, st, out_dir)
    print('All packaging done successfully ->', out_dir, flush=True)
    return 0

if __name__ == '__main__':
    sys.exit(main())
