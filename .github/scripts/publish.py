#!/usr/bin/env python3
"""Rudy Map copy for 步程試算: decide whether to publish, check the file, write manifest.json.

  python3 publish.py decide HEAD.txt DEPLOYED.json FORCE   outputs for the workflow (GITHUB_OUTPUT)
  python3 publish.py same FILE SHA256 BYTES                exit 0 if the file has this size and SHA-256
  python3 publish.py manifest FILE OUT.json                check the file and describe it; the official
                                                           HEAD values come in ETAG, LAST_MODIFIED, BYTES

HEAD.txt is the output of `curl -sSIL` on the official file (redirects included); DEPLOYED.json is the
manifest.json published now ({} if there is none). Standard library only.
"""
import datetime, gzip, hashlib, json, os, struct, sys

BASE = 'https://rudymap.tw/v1'


def head(path):
    """Headers of the last response in `curl -sSIL` output (after the redirects), keys in lower case."""
    blocks = []
    for line in open(path, encoding='latin-1'):
        line = line.rstrip('\r\n')
        if line.startswith('HTTP/'):
            p = line.split()
            blocks.append({'status': p[1] if len(p) > 1 else ''})
        elif blocks and ':' in line:
            k, v = line.split(':', 1)
            blocks[-1][k.strip().lower()] = v.strip()
    if not blocks or blocks[-1]['status'] != '200':
        sys.exit('HEAD did not end in 200: %s' % (blocks[-1]['status'] if blocks else 'no response'))
    h = blocks[-1]
    n = int(h.get('content-length') or 0)
    if n <= 0:
        sys.exit('HEAD gave no size')
    return {'etag': h.get('etag', ''), 'last_modified': h.get('last-modified', ''), 'bytes': n}


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def output(**kv):
    lines = ''.join('%s=%s\n' % (k, v) for k, v in kv.items())
    print(lines, end='')
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as o:
            o.write(lines)


def decide(head_path, deployed_path, force):
    h = head(head_path)
    try:
        d = json.load(open(deployed_path, encoding='utf-8'))
    except (OSError, ValueError):
        d = {}
    s = d.get('source') or {}
    # rudymap.tw sends the file from several mirrors, and each gives the same file its own ETag and date (2026-12-17:
    # "80944a…-64" at 19:17 and "6b22cff9-13b71bd3" at 17:52 for one version), so a version is told by its size.
    same = bool(d.get('sha256')) and s.get('bytes') == h['bytes']
    print('official:', json.dumps(h), '| published:', json.dumps(s) if s else 'none', '| same size:', same)
    output(deploy=str(force or not same).lower(), same=str(same).lower(), key='rudymap-%d' % h['bytes'],
           etag=h['etag'], last_modified=h['last_modified'], bytes=h['bytes'], sha256=d.get('sha256', '') if same else '')


def pmtiles(path):
    """Header fields and metadata of a PMTiles v3 file; exits if the file is not whole."""
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        b = f.read(127)
        if len(b) < 127 or b[:7] != b'PMTiles' or b[7] != 3:
            sys.exit('not a PMTiles v3 file')
        q = struct.unpack_from('<11Q', b, 8)
        names = ('root', 'metadata', 'leaves', 'data')
        for i, k in enumerate(names):
            if q[2 * i] + q[2 * i + 1] > size:
                sys.exit('the %s section runs past the end of the file' % k)
        icomp, minz, maxz = b[97], b[100], b[101]
        w, s, e, n = struct.unpack_from('<4i', b, 102)
        f.seek(q[2])
        m = f.read(q[3])
    if icomp == 2:
        m = gzip.decompress(m)
    elif icomp != 1:
        sys.exit('metadata compression %d is not handled' % icomp)
    return size, {'min_zoom': minz, 'max_zoom': maxz, 'bounds': [w / 1e7, s / 1e7, e / 1e7, n / 1e7],
                  'tiles': q[8]}, json.loads(m)


def manifest(path, out):
    h = {'etag': os.environ.get('ETAG', ''), 'last_modified': os.environ.get('LAST_MODIFIED', ''),
         'bytes': int(os.environ.get('BYTES') or 0)}
    size, hd, meta = pmtiles(path)
    if size != h['bytes']:
        sys.exit('the file has %d bytes; HEAD said %d' % (size, h['bytes']))
    if not meta.get('version'):
        sys.exit('no version in the metadata')
    name = os.path.basename(path)
    man = {
        'file': name, 'bytes': size, 'sha256': sha256(path), 'version': meta['version'],
        'attribution': meta.get('attribution', ''), 'min_zoom': hd['min_zoom'], 'max_zoom': hd['max_zoom'],
        'bounds': hd['bounds'], 'tiles': hd['tiles'],
        'source': dict(h, url=BASE + '/' + name),
        'built': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    }
    with open(out, 'w', encoding='utf-8') as o:
        json.dump(man, o, ensure_ascii=False, indent=1)
        o.write('\n')
    print(json.dumps(man, ensure_ascii=False, indent=1))


def same(path, sha, n):
    ok = os.path.getsize(path) == int(n) and sha256(path) == sha
    print('published copy', 'matches' if ok else 'does not match', 'manifest.json')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['decide'] and len(a) == 4:
        decide(a[1], a[2], a[3].lower() == 'true')
    elif a[:1] == ['same'] and len(a) == 4:
        same(a[1], a[2], a[3])
    elif a[:1] == ['manifest'] and len(a) == 3:
        manifest(a[1], a[2])
    else:
        sys.exit(__doc__)
