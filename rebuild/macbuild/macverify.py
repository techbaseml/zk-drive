"""Offline checks for the two target ZK DRIVE macOS bundles."""
from hashlib import sha256, sha1
from pathlib import Path
from struct import unpack_from as unpack
import os
import plistlib
import sys

if not __debug__:
    raise RuntimeError('This checker requires assertions enabled')


def verify_binary(binary, cpu):
    data = binary.read_bytes()
    assert data[:4] == b'\xcf\xfa\xed\xfe' and unpack('<I',data,4)[0] == cpu, binary
    count = unpack('<I',data,16)[0]
    pos = 32
    for _ in range(count):
        cmd, size = unpack('<2I', data, pos)
        if cmd == 0x1D:
            offset, size = unpack('<2I',data,pos+8)
            break
        pos += size
    else:
        raise ValueError(f'No signature for {binary}')
    raw = data[offset:offset+size]
    magic, size, nslot = unpack('>III',raw)
    assert magic == 0xfade0cc0 and size <= len(raw), binary
    blobs = {}
    for i in range(nslot):
        slot, pos = unpack('>2I',raw,12+i*8)
        length = unpack('>I',raw,pos+4)[0]
        blobs[slot] = raw[pos:pos+length]
    cd = blobs[0]
    magic,length,version,flags,h,ident,s,c,limit,hs,ht,plat,ps = unpack('>9I4B',cd)
    assert (magic,length,flags,limit,hs,ht) == (0xfade0c02,len(cd),2,offset,32,2), binary
    assert s in (2,3) and ps==12 and c==(limit+4095)//4096 and h+c*hs==len(cd), binary
    for i in range(c):
        block = data[i*4096:min((i+1)*4096,limit)]
        assert sha256(block).digest() == cd[h+i*hs:h+(i+1)*hs], (binary,i)
    if s == 3:
        base = binary.parents[1] if binary.parent.name == 'MacOS' else binary.parent
        info = base/'Info.plist' if binary.parent.name=='MacOS' else base/'Resources/Info.plist'
        blobs[1] = info.read_bytes()
        blobs[3] = (base/'_CodeSignature/CodeResources').read_bytes()
        assert cd[ident:].split(b'\0',1)[0].decode() == plistlib.loads(blobs[1])['CFBundleIdentifier'], binary
    for i in range(1,s+1):
        digest = sha256(blobs[i]).digest() if i in blobs else bytes(hs)
        assert digest == cd[h-i*hs:h-(i-1)*hs], (binary,'slot',i)
    return sha256(cd).digest()[:20]


def verify_app(app,arch):
    cpu = {'arm64':0x0100000c, 'x64':0x01000007}[arch]
    hashes = {}
    for p in app.rglob('*'):
        if p.is_symlink():
            assert p.exists() and p.resolve().is_relative_to(app.resolve()), p
        elif p.is_file():
            with p.open('rb') as f:
                if f.read(4) == b'\xcf\xfa\xed\xfe':
                    hashes[p.resolve()] = verify_binary(p,cpu)
    assert len(hashes)==14, len(hashes)
    count = 0
    for seal in app.rglob('_CodeSignature/CodeResources'):
        base = seal.parents[1]
        d = plistlib.loads(seal.read_bytes())
        for name,record in d['files2'].items():
            p = base/name
            if 'cdhash' in record:
                if p.suffix == '.framework':
                    p = p/p.stem
                elif p.suffix == '.app':
                    p = p/'Contents/MacOS'/p.stem
                assert record['cdhash']==hashes[p.resolve()], p
            else:
                assert record['hash2'] == sha256(p.read_bytes()).digest(), p
            count += 1
        for name,record in d['files'].items():
            digest = record['hash'] if isinstance(record,dict) else record
            assert digest == sha1((base/name).read_bytes()).digest(), name
        if base == app/'Contents':
            for asar in ('app','game'):
                assert 'Resources/'+asar+'.asar' in d['files2']
    assert count==248, count
    print(arch, len(hashes),'ad-hoc Mach-O binaries and',count,'resource seals verified')


if __name__ == '__main__':
    for path in sys.argv[1:]:
        verify_app(Path(path)/'ZK DRIVE.app', Path(path).name)
