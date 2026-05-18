from __future__ import annotations

import platform
import sys
from typing import List, Dict

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

    @staticmethod
    def disable() -> None:
        Colors.HEADER = Colors.BLUE = Colors.CYAN = ""
        Colors.GREEN = Colors.YELLOW = Colors.RED = ""
        Colors.END = Colors.BOLD = ""


def print_banner(version: str) -> None:
    print(f"\n{Colors.CYAN}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}CYBER SCANNER v{version}{Colors.END}")
    print("Advanced network scanning wrapper for nmap")
    print(f"{Colors.CYAN}{'='*70}{Colors.END}\n")


def print_scan_report(results: Dict[str, object], risk_findings: List[Dict[str, object]]) -> None:
    print(f"\n{Colors.CYAN}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}SCAN REPORT #{results['scan_id']}{Colors.END}")
    print(f"{Colors.CYAN}{'='*70}{Colors.END}")
    print(f"Target     : {results['target']}")
    print(f"Time       : {results['timestamp']}")
    print(f"Scan Type  : {results['scan_type']}")
    print(f"Hosts Up   : {results['hosts_up']}")
    print(f"Open Ports : {len(results['open_ports'])}")

    if results['open_ports']:
        print(f"\n{Colors.GREEN}OPEN PORTS{Colors.END}")
        for port in results['open_ports']:
            version = " ".join(filter(None, [port['product'], port['version'], port['extrainfo']]))
            print(f"  {port['port']:<12} {port['service']:<15} {version}")
    else:
        print(f"\n{Colors.YELLOW}No open ports detected or host is down.{Colors.END}")

    if risk_findings:
        print(f"\n{Colors.RED}Risk Findings{Colors.END}")
        for finding in risk_findings:
            print(f"  [{finding['severity']}] Port {finding['port']} ({finding['name']}) - {finding['reason']}")
    elif results['open_ports']:
        print(f"\n{Colors.GREEN}No high-risk ports detected.{Colors.END}")
    print(f"{Colors.CYAN}{'='*70}{Colors.END}\n")


def print_history(history: List[Dict[str, object]]) -> None:
    if not history:
        print("No scan history available.")
        return

    print(f"\n{Colors.CYAN}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}SCAN HISTORY ({len(history)} scans){Colors.END}")
    print(f"{Colors.CYAN}{'='*70}{Colors.END}")
    for item in history:
        print(f"  [{item['scan_id']}] {item['timestamp']} | {item['scan_type']:<15} | {item['target']:<20} | {len(item['open_ports'])} ports")
    print(f"{Colors.CYAN}{'='*70}{Colors.END}\n")


def prompt_menu() -> None:
    print("1. Quick scan (top 100 ports)")
    print("2. Comprehensive scan (all ports + service detection)")
    print("3. Stealth scan (SYN scan, may require admin/root)")
    print("4. UDP scan (top UDP ports)")
    print("5. Ping sweep (host discovery)")
    print("6. Vulnerability scan (NSE vuln scripts)")
    print("7. Custom port scan")
    print("8. View history")
    print("9. Export master report")
    print("10. Exit")


def platform_name() -> str:
    return platform.system()
