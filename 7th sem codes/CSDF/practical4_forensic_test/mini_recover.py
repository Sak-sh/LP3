import os, sys, argparse, struct

SOI = b'\xff\xd8'   # JPEG start marker
EOI = b'\xff\xd9'   # JPEG end marker
SECTOR = 512

def scan_mbr(path):
    with open(path, 'rb') as f:
        f.seek(0)
        sec0 = f.read(SECTOR)
        if len(sec0) < SECTOR:
            print("Image too small.")
            return
        if sec0[510:512] == b'\x55\xaa':
            print("MBR signature found.")
            for i in range(4):
                entry = sec0[446 + 16*i:446 + 16*(i+1)]
                typ = entry[4]
                start = struct.unpack_from("<I", entry, 8)[0]
                count = struct.unpack_from("<I", entry, 12)[0]
                if typ != 0x00 and count != 0:
                    print(f" Part {i+1}: type=0x{typ:02x}, start_lba={start}, sectors={count}, offset={start*SECTOR}")
        else:
            print("No MBR signature at offset 0.")

def carve_jpgs(path, outdir):
    os.makedirs(outdir, exist_ok=True)
    data = open(path,'rb').read()
    idx = 0
    found = 0
    while True:
        s = data.find(SOI, idx)
        if s == -1:
            break
        e = data.find(EOI, s+2)
        if e == -1:
            break
        # include EOI bytes
        jpg = data[s:e+2]
        if len(jpg) > 512:  # sanity check
            fname = os.path.join(outdir, f"carved_{found:03d}.jpg")
            with open(fname,'wb') as out:
                out.write(jpg)
            print(f"Carved {fname} at offset {s} size {len(jpg)}")
            found += 1
        idx = e+2
    if found == 0:
        print("No JPEGs carved.")
    else:
        print(f"Done. {found} JPEG(s) carved into {outdir}.")

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--image', required=True)
    p.add_argument('--scan', action='store_true')
    p.add_argument('--carve', action='store_true')
    p.add_argument('--out', default='carved')
    args = p.parse_args()

    if not os.path.exists(args.image):
        print("Image not found:", args.image)
        sys.exit(1)

    if not args.scan and not args.carve:
        print("Nothing to do. Use --scan and/or --carve")
        sys.exit(0)

    if args.scan:
        scan_mbr(args.image)
    if args.carve:
        carve_jpgs(args.image, args.out)

if __name__ == '__main__':
    main()
