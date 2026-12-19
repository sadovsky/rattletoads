# Converts the 256x240 binary PPM frames written by blargg_run to PNG (2x scale). Display glue.
import sys, zlib, struct
def conv(src, dst, scale=2):
    d=open(src,'rb').read(); assert d.startswith(b'P6\n256 240\n255\n'); px=d[15:]
    w,h=256*scale,240*scale; raw=bytearray()
    for y in range(h):
        raw.append(0); row=px[(y//scale)*768:(y//scale+1)*768]
        for x in range(w): raw+=row[(x//scale)*3:(x//scale)*3+3]
    def chunk(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    open(dst,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(raw),9))+chunk(b'IEND',b''))
for s in sys.argv[1:]: conv(s, s[:-4]+'.png')
