from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import load_config
from .parser import parse_xml_output
from .reporter import export_master_report, save_scan_report
from .risk import assess_risk
from .ui import Colors
from .validator import validate_target, validate_ports

VALID_TIMINGS = {"T0", "T1", "T2", "T3", "T4", "T5"}


class CyberScanner:
    def __init__(self, config_path: Optional[Path] = None) -> None:
        self.config = load_config(config_path or Path("config.yaml"))
        self.scan_dir = Path(self.config["scan_dir"])
        self.history_file = Path(self.config["history_file"])
        self.scan_dir.mkdir(parents=True, exist_ok=True)
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.scan_history = self._load_history()
        self.scan_count = len(self.scan_history)
        self.version = "3.1.0"
        self.is_windows = platform.system() == "Windows"
        self.is_elevated = self._check_elevation()

    def _check_elevation(self) -> bool:
        if self.is_windows:
            return True
        return getattr(os, "geteuid", lambda: 0)() == 0

    def check_nmap_installed(self) -> bool:
        try:
            result = subprocess.run(["nmap", "--version"], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"{Colors.GREEN}{result.stdout.splitlines()[0]}{Colors.END}")
                return True
            print(f"{Colors.RED}Nmap is installed but returned an unexpected status.{Colors.END}")
        except FileNotFoundError:
            print(f"{Colors.RED}Nmap not found. Install nmap and add it to PATH.{Colors.END}")
        except subprocess.TimeoutExpired:
            print(f"{Colors.RED}Nmap check timed out.{Colors.END}")
        return False

    def _run_nmap(self, cmd: List[str], timeout: int) -> Optional[str]:
        try:
            process = subprocess.run(cmd + ["-oX", "-"], capture_output=True, text=True, timeout=timeout)
            if process.returncode != 0:
                stderr_text = process.stderr.strip()
                if stderr_text:
                    print(f"{Colors.RED}Nmap error: {stderr_text}{Colors.END}")
            stdout_text = process.stdout.strip()
            if not stdout_text:
                return None
            return stdout_text
        except subprocess.TimeoutExpired:
            print(f"{Colors.RED}Scan timed out after {timeout} seconds.{Colors.END}")
        except PermissionError:
            print(f"{Colors.RED}Permission denied. Run as root/admin for this scan type.{Colors.END}")
        except OSError as error:
            print(f"{Colors.RED}Execution error: {error}{Colors.END}")
        return None

    def _finish(self, xml: Optional[str], target: str, scan_type: str) -> Optional[Dict[str, Any]]:
        if not xml:
            return None
        results = parse_xml_output(xml, target, scan_type, self.scan_count + 1)
        self.scan_history.append({k: v for k, v in results.items() if k != "raw_xml"})
        self.scan_count += 1
        self._persist_history()
        return results

    def _load_history(self) -> List[Dict[str, Any]]:
        if not self.history_file.exists():
            return []
        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                return [entry for entry in __import__("json").load(f) if isinstance(entry, dict)]
        except Exception:
            return []

    def _persist_history(self) -> None:
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                __import__("json").dump(self.scan_history, f, indent=2)
        except Exception as exc:
            print(f"{Colors.YELLOW}Warning: Could not persist scan history: {exc}{Colors.END}")

    def quick_scan(self, target: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        print(f"Quick scan: {target}")
        xml = self._run_nmap(["nmap", "-F", f"-T{timing}", "--open", target], self.config["quick_timeout"])
        return self._finish(xml, target, "quick")

    def comprehensive_scan(self, target: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        print(f"Comprehensive scan: {target}")
        xml = self._run_nmap(["nmap", "-p-", "-sV", "-sC", "-O", f"-T{timing}", "--open", target], self.config["comprehensive_timeout"])
        return self._finish(xml, target, "comprehensive")

    def stealth_scan(self, target: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        if not self.is_elevated and not self.is_windows:
            print(f"{Colors.RED}Stealth scan requires elevated privileges on Unix-like systems.{Colors.END}")
            return None
        print(f"Stealth scan: {target}")
        xml = self._run_nmap(["nmap", "-sS", "-F", f"-T{timing}", target], self.config["stealth_timeout"])
        return self._finish(xml, target, "stealth")

    def udp_scan(self, target: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        print(f"UDP scan: {target}")
        xml = self._run_nmap([
            "nmap",
            "-sU",
            f"--top-ports", str(self.config["udp_top_ports"]),
            f"-T{timing}",
            "--open",
            target,
        ], self.config["udp_timeout"])
        return self._finish(xml, target, "udp")

    def ping_sweep(self, target: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        print(f"Ping sweep: {target}")
        xml = self._run_nmap(["nmap", "-sn", f"-T{timing}", target], self.config["quick_timeout"])
        return self._finish(xml, target, "ping")

    def vuln_scan(self, target: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        print(f"Vulnerability scan: {target}")
        xml = self._run_nmap(["nmap", "-sV", "--script", "vuln", f"-T{timing}", target], self.config["vuln_timeout"])
        return self._finish(xml, target, "vuln")

    def os_scan(self, target: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        print(f"OS detection scan: {target}")
        xml = self._run_nmap(["nmap", "-O", f"-T{timing}", target], self.config["comprehensive_timeout"])
        return self._finish(xml, target, "os")

    def custom_scan(self, target: str, ports: str, timing: str = "T4") -> Optional[Dict[str, Any]]:
        valid, message = validate_ports(ports)
        if not valid:
            print(f"{Colors.RED}Invalid port specification: {message}{Colors.END}")
            return None
        print(f"Custom scan: {target} ports {ports}")
        xml = self._run_nmap(["nmap", "-p", ports, "-sV", f"-T{timing}", "--open", target], self.config["custom_timeout"])
        return self._finish(xml, target, "custom")

    def display_results(self, results: Dict[str, Any]) -> None:
        risk_findings = assess_risk(results.get("open_ports", []))
        from .ui import print_scan_report
        print_scan_report(results, risk_findings)

    def show_history(self) -> None:
        from .ui import print_history
        print_history(self.scan_history)

    def save_results(self, results: Dict[str, Any]) -> None:
        paths = save_scan_report(results, self.scan_dir)
        print("Saved results:")
        for path in paths:
            print(f"  {path}")

    def export_master_report(self) -> None:
        path = export_master_report(self.scan_history, self.scan_dir)
        print(f"Master report exported to: {path}")

    def run_batch(self, targets: List[str], scan_type: str, ports: Optional[str] = None, timing: str = "T4") -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for target in targets:
            if not validate_target(target):
                print(f"{Colors.RED}Skipping invalid target: {target}{Colors.END}")
                continue
            scan_func = {
                "quick": self.quick_scan,
                "comprehensive": self.comprehensive_scan,
                "stealth": self.stealth_scan,
                "udp": self.udp_scan,
                "ping": self.ping_sweep,
                "vuln": self.vuln_scan,
                "os": self.os_scan,
                "custom": lambda t: self.custom_scan(t, ports or "")
            }[scan_type]
            result = scan_func(target) if scan_type != "custom" else scan_func(target)
            if result:
                results.append(result)
        return results

    @staticmethod
    def normalize_timing(timing: str) -> str:
        if timing not in VALID_TIMINGS:
            return "T4"
        return timing
