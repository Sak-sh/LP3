import sys, re
from email import policy
from email.parser import Parser

IP_RE = re.compile(r'\b((?:\d{1,3}\.){3}\d{1,3})\b')

def read_input(path=None):
    if path:
        return open(path, 'r', encoding='utf-8', errors='ignore').read()
    return sys.stdin.read()

def split_header(raw):
    # keep only header portion (stop at first empty line)
    return raw.split('\n\n', 1)[0] if '\n\n' in raw else raw

def get_received_blocks(header_text):
    lines = header_text.splitlines()
    blocks = []
    cur = None
    for ln in lines:
        if re.match(r'(?i)^received:', ln):
            if cur: blocks.append('\n'.join(cur))
            cur = [ln]
        elif cur and (ln.startswith(' ') or ln.startswith('\t')):
            cur.append(ln)
        else:
            if cur:
                blocks.append('\n'.join(cur))
                cur = None
    if cur: blocks.append('\n'.join(cur))
    return blocks

def extract_ips(txt):
    return IP_RE.findall(txt)

def is_private(ip):
    a,b,_,_ = map(int, ip.split('.'))
    return a==10 or (a==172 and 16<=b<=31) or (a==192 and b==168) or a==127

def main():
    path = sys.argv[1] if len(sys.argv)>1 else None
    raw = read_input(path)
    header = split_header(raw)
    parser = Parser(policy=policy.default)
    msg = parser.parsestr(header)

    print("=== Basic fields ===")
    for f in ('From','To','Subject','Date','Message-ID','Return-Path','X-Originating-IP'):
        print(f"{f}: {msg.get(f)}")

    recs = get_received_blocks(header)
    print(f"\n=== Received hops (count={len(recs)}) ===")
    for i, r in enumerate(recs,1):
        ips = extract_ips(r)
        print(f"\nHop #{i}:")
        print(r if len(r)<300 else r[:300]+" ...")
        print("IPs:", ips or "None")

    # likely origin: bottom-most Received block (last in list)
    origin_ip = None
    if recs:
        bottom_ips = extract_ips(recs[-1])
        for ip in bottom_ips:
            if not is_private(ip):
                origin_ip = ip
                break
        if not origin_ip and bottom_ips:
            origin_ip = bottom_ips[0]
    print("\n=== Likely origin IP ===")
    print(origin_ip or "Not found")

    print("\nNote: Headers can be forged; for strong attribution collect MTA logs & ISP cooperation.")

if __name__ == "__main__":
    main()
