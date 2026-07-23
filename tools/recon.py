#!/usr/bin/env python3
"""
recon.py - mini recon tool: port scan + banner grab + subdomain enum
Dibuat karena males ngetik nmap dan lookup subdomain satu-satu tiap mulai pentest.

Cara pakai:
    python recon.py scanme.nmap.org
    python recon.py scanme.nmap.org --ports 20-1024 --threads 100
    python recon.py nmap.org --subdomains wordlist.txt

Catatan: cuma scan target yang memang boleh di-scan (misal scanme.nmap.org,
yang disediakan resmi oleh proyek Nmap buat latihan) atau aset milik sendiri.
"""

import argparse
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 465, 587, 993, 995, 3306, 3389, 8080, 8443]

DEFAULT_SUBDOMAINS = [
    "www", "mail", "ftp", "webmail", "smtp", "pop", "ns1", "ns2", "vpn",
    "api", "dev", "staging", "test", "admin", "portal", "blog", "shop", "cdn",
]


def resolve(target):
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        return None


def parse_port_range(spec):
    if "-" in spec:
        start, end = spec.split("-", 1)
        return list(range(int(start), int(end) + 1))
    return COMMON_PORTS


def scan_port(ip, port, timeout):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            if s.connect_ex((ip, port)) == 0:
                banner = grab_banner(s)
                return port, banner
    except OSError:
        pass
    return None


def grab_banner(sock):
    try:
        sock.settimeout(1.2)
        data = sock.recv(128)
        return data.decode(errors="replace").strip().replace("\r\n", " | ")
    except Exception:
        return ""


def scan_ports(ip, ports, timeout=1.0, threads=50):
    open_ports = []
    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = {pool.submit(scan_port, ip, p, timeout): p for p in ports}
        for future in as_completed(futures):
            result = future.result()
            if result:
                open_ports.append(result)
    return sorted(open_ports, key=lambda x: x[0])


def enum_subdomains(domain, wordlist):
    found = []
    with ThreadPoolExecutor(max_workers=30) as pool:
        futures = {pool.submit(resolve, f"{sub}.{domain}"): sub for sub in wordlist}
        for future in as_completed(futures):
            sub = futures[future]
            ip = future.result()
            if ip:
                found.append((f"{sub}.{domain}", ip))
    return sorted(found)


def main():
    parser = argparse.ArgumentParser(description="Mini recon tool — port scan, banner grab, subdomain enum")
    parser.add_argument("target", help="Domain atau IP target (hanya scan yang berizin)")
    parser.add_argument("--ports", default=None, help="Range port, contoh 1-1024 (default: common ports)")
    parser.add_argument("--timeout", type=float, default=1.0, help="Timeout per port (detik)")
    parser.add_argument("--threads", type=int, default=50, help="Jumlah thread paralel")
    parser.add_argument("--subdomains", default=None, help="Path wordlist untuk subdomain enum (opsional)")
    args = parser.parse_args()

    print(f"[*] Target        : {args.target}")
    ip = resolve(args.target)
    if not ip:
        print("[!] Gagal resolve target, berhenti.")
        sys.exit(1)
    print(f"[*] Resolved IP    : {ip}")

    ports = parse_port_range(args.ports) if args.ports else COMMON_PORTS
    print(f"[*] Port di-scan   : {len(ports)} port")

    start = time.time()
    open_ports = scan_ports(ip, ports, timeout=args.timeout, threads=args.threads)
    elapsed = time.time() - start

    print(f"\n[+] Hasil port scan ({elapsed:.2f}s):")
    if open_ports:
        for port, banner in open_ports:
            label = f"{banner[:60]}" if banner else "(no banner)"
            print(f"    {port:>5}/tcp  open   {label}")
    else:
        print("    Tidak ada port terbuka dari daftar yang di-scan.")

    if args.subdomains:
        try:
            with open(args.subdomains) as f:
                wordlist = [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            wordlist = DEFAULT_SUBDOMAINS
    else:
        wordlist = DEFAULT_SUBDOMAINS

    print(f"\n[*] Subdomain enum ({len(wordlist)} kandidat)...")
    subs = enum_subdomains(args.target, wordlist)
    if subs:
        for host, host_ip in subs:
            print(f"    {host:<28} -> {host_ip}")
    else:
        print("    Tidak ada subdomain yang ke-resolve dari wordlist ini.")


if __name__ == "__main__":
    main()
