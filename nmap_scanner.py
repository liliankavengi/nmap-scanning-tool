#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from nmap_scanner import CyberScanner, validate_target
from nmap_scanner.ui import Colors, print_banner, prompt_menu


def interactive_mode(scanner: CyberScanner) -> None:
    while True:
        print("\n" + "-" * 60)
        print("Cyber Scanner Command Center")
        print("-" * 60)
        prompt_menu()
        choice = input("Select an option (1-11): ").strip()

        if choice == "11":
            print("Exiting.")
            break

        if choice == "9":
            scanner.show_history()
            continue
        if choice == "10":
            scanner.export_master_report()
            continue

        if choice not in {str(i) for i in range(1, 9)}:
            print("Invalid option.")
            continue

        target = input("Target (IP/CIDR/domain): ").strip()
        if not target:
            print("Target cannot be empty.")
            continue
        if not validate_target(target):
            print(f"Invalid target: {target}")
            continue

        timing = "T4"
        results = None
        if choice == "1":
            results = scanner.quick_scan(target, timing)
        elif choice == "2":
            results = scanner.comprehensive_scan(target, timing)
        elif choice == "3":
            results = scanner.stealth_scan(target, timing)
        elif choice == "4":
            results = scanner.udp_scan(target, timing)
        elif choice == "5":
            results = scanner.ping_sweep(target, timing)
        elif choice == "6":
            results = scanner.vuln_scan(target, timing)
        elif choice == "7":
            ports = input("Ports (e.g. 22,80,443 or 1-1000): ").strip()
            if not ports:
                print("Ports cannot be empty.")
                continue
            results = scanner.custom_scan(target, ports, timing)
        elif choice == "8":
            results = scanner.os_scan(target, timing)

        if results:
            scanner.display_results(results)
            if input("Save results? (y/n): ").strip().lower() == "y":
                scanner.save_results(results)


def cli_mode(scanner: CyberScanner, args: argparse.Namespace) -> None:
    raw_targets = args.targets or args.target
    if not raw_targets:
        print("No target specified.")
        sys.exit(1)
    targets = [item.strip() for item in raw_targets.split(",") if item.strip()]
    if not targets:
        print("No valid targets provided.")
        sys.exit(1)

    timing = scanner.normalize_timing(args.timing)
    if args.scan_type == "custom" and not args.ports:
        print("--ports is required for custom scan.")
        sys.exit(1)

    results = scanner.run_batch(targets, args.scan_type, args.ports, timing)
    if not results:
        print("No scan results were produced.")
        return

    for result in results:
        scanner.display_results(result)
        if args.save:
            scanner.save_results(result)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Cyber Scanner - Advanced nmap wrapper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--target", "-t", help="Single target IP, CIDR, or domain.")
    parser.add_argument("--targets", help="Comma-separated list of targets.")
    parser.add_argument("--scan-type", "-s",
        choices=["quick", "comprehensive", "stealth", "udp", "ping", "vuln", "os", "custom"],
        default="quick",
        help="Scan mode.")
    parser.add_argument("--ports", "-p", help="Ports for custom scan, e.g. 22,80,443 or 1-1000.")
    parser.add_argument("--timing", "-T",
        choices=["T0", "T1", "T2", "T3", "T4", "T5"],
        default="T4",
        help="Nmap timing template.")
    parser.add_argument("--save", action="store_true", help="Save results after a scan.")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI color output.")
    args = parser.parse_args()

    if args.no_color:
        Colors.disable()

    scanner = CyberScanner()
    print_banner(scanner.version)

    if not scanner.check_nmap_installed():
        sys.exit(1)

    if args.target or args.targets:
        cli_mode(scanner, args)
    else:
        interactive_mode(scanner)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        sys.exit(0)
