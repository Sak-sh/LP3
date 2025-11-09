#!/usr/bin/env python3
"""
wifi_bruteforce_detector.py

- Sniffs 802.11 management frames (Authentication / Association responses)
- Tracks failed attempts per source MAC in a sliding time window
- On threshold breach, attempts to deauthenticate / remove the station via hostapd_cli / iw

Run as root. Requires scapy, hostapd_cli and iw installed.
"""

import time
import subprocess
import argparse
from collections import defaultdict, deque
from scapy.all import sniff
from scapy.layers.dot11 import Dot11, Dot11Auth, Dot11AssoResp, Dot11Deauth, Dot11Disas

# --- Configurable parameters ---
WINDOW_SECONDS = 60           # sliding window length
FAIL_THRESHOLD = 10           # failed attempts in WINDOW to trigger block
BLOCK_COOLDOWN = 300          # seconds to wait before re-blocking same MAC
# -------------------------------

# state
failures = defaultdict(lambda: deque())  # mac -> deque([timestamp, ...])
last_blocked = {}                        # mac -> last blocked timestamp

def block_client(mac, ap_iface):
    """Attempt to block the client using hostapd_cli and iw."""
    print(f"[!] Blocking {mac} at {time.strftime('%Y-%m-%d %H:%M:%S')}")
    try:
        # Deauthenticate via hostapd_cli (requires ctrl_interface in hostapd.conf)
        subprocess.run(["hostapd_cli", "-i", ap_iface, "deauthenticate", mac],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    except FileNotFoundError:
        print("hostapd_cli not found; skipping hostapd deauth.")

    try:
        # Remove station from driver table (may require AP interface name)
        subprocess.run(["iw", "dev", ap_iface, "station", "del", mac],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    except FileNotFoundError:
        print("iw not found; skipping station delete.")

    last_blocked[mac] = time.time()

def prune_and_count(mac):
    """Prune old timestamps and return count of failures within WINDOW_SECONDS."""
    q = failures[mac]
    cutoff = time.time() - WINDOW_SECONDS
    while q and q[0] < cutoff:
        q.popleft()
    return len(q)

def handle_packet(pkt, ap_iface, watched_ssid=None):
    """
    Called for each sniffed packet.
    We look for:
     - Dot11Auth with a status field (response from AP often has status != 0 on failure)
     - Dot11AssoResp with status != 0 (association rejected)
     - Deauth/Disassoc frames (could indicate attack or defensive actions)
    """
    if not pkt.haslayer(Dot11):
        return

    dot11 = pkt.getlayer(Dot11)

    # We are interested in management frame responses / auth frames.
    # Authentication responses: Dot11Auth
    if pkt.haslayer(Dot11Auth):
        auth = pkt.getlayer(Dot11Auth)
        # Dot11Auth fields: algorithm, seqnum, status
        # status == 0 => success. Non-zero => failure.
        try:
            src = dot11.addr2  # who sent the packet
            # Many APs send Auth responses; we care about responses with non-zero status
            status = int(getattr(auth, 'status', 0))
        except Exception:
            return

        if status != 0:
            # record a failure against the claimant (addr1/addr2 semantics vary)
            offender = dot11.addr1 or dot11.addr2 or dot11.addr3
            if offender:
                failures[offender].append(time.time())
                count = prune_and_count(offender)
                print(f"[+] Auth failure from {offender} (status={status}) count={count}")
                # decide to block
                if count >= FAIL_THRESHOLD:
                    # respect cooldown
                    last = last_blocked.get(offender, 0)
                    if time.time() - last >= BLOCK_COOLDOWN:
                        block_client(offender, ap_iface)

    # Association Response: Dot11AssoResp (assoc failed if status != 0)
    if pkt.haslayer(Dot11AssoResp):
        resp = pkt.getlayer(Dot11AssoResp)
        try:
            status = int(getattr(resp, 'status', 0))
            offender = dot11.addr1 or dot11.addr2 or dot11.addr3
        except Exception:
            return

        if status != 0 and offender:
            failures[offender].append(time.time())
            count = prune_and_count(offender)
            print(f"[+] Assoc response failure from {offender} (status={status}) count={count}")
            if count >= FAIL_THRESHOLD:
                last = last_blocked.get(offender, 0)
                if time.time() - last >= BLOCK_COOLDOWN:
                    block_client(offender, ap_iface)

    # Optional: detect tons of probe requests (may indicate scanning)
    # (Probe requests are Dot11 subtype ProbeReq; scapy exposes Dot11Elt/SSID)
    # You can extend the script to count probe requests by looking at Dot11 subtype==4.

def main():
    parser = argparse.ArgumentParser(description="Detect Wi-Fi brute-force attempts and block offending clients.")
    parser.add_argument("-i", "--iface", required=True, help="monitor-mode interface to sniff (e.g. wlan0mon) OR AP interface used by hostapd")
    parser.add_argument("--ssid", help="(optional) SSID to restrict detection to", default=None)
    parser.add_argument("--window", type=int, help="sliding window seconds", default=WINDOW_SECONDS)
    parser.add_argument("--threshold", type=int, help="failed attempts threshold", default=FAIL_THRESHOLD)
    args = parser.parse_args()

    global WINDOW_SECONDS, FAIL_THRESHOLD
    WINDOW_SECONDS = args.window
    FAIL_THRESHOLD = args.threshold

    print(f"Starting detector on iface={args.iface}, window={WINDOW_SECONDS}s, threshold={FAIL_THRESHOLD}")
    print("Needs root, hostapd_cli and iw for blocking. Press Ctrl+C to quit.")

    # sniff forever; our callback will handle packets
    sniff(iface=args.iface, prn=lambda p: handle_packet(p, args.iface, args.ssid), store=False)

if __name__ == "__main__":
    main()
