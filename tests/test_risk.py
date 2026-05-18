"""Tests for risk assessment and HTML report generation."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from nmap_scanner import RISKY_PORTS, SEVERITY_ORDER, build_html_report


class TestRiskyPortsDatabase:
    def test_critical_telnet(self):
        assert RISKY_PORTS["23"]["severity"] == "CRITICAL"

    def test_critical_redis(self):
        assert RISKY_PORTS["6379"]["severity"] == "CRITICAL"

    def test_critical_mongodb(self):
        assert RISKY_PORTS["27017"]["severity"] == "CRITICAL"

    def test_critical_elasticsearch(self):
        assert RISKY_PORTS["9200"]["severity"] == "CRITICAL"

    def test_high_ftp(self):
        assert RISKY_PORTS["21"]["severity"] == "HIGH"

    def test_high_smb(self):
        assert RISKY_PORTS["445"]["severity"] == "HIGH"

    def test_high_rdp(self):
        assert RISKY_PORTS["3389"]["severity"] == "HIGH"

    def test_all_entries_have_required_keys(self):
        for port, info in RISKY_PORTS.items():
            assert "name" in info, f"Port {port} missing 'name'"
            assert "severity" in info, f"Port {port} missing 'severity'"
            assert "reason" in info, f"Port {port} missing 'reason'"

    def test_all_severities_are_valid(self):
        valid = set(SEVERITY_ORDER.keys())
        for port, info in RISKY_PORTS.items():
            assert info["severity"] in valid, (
                f"Port {port} has unknown severity '{info['severity']}'"
            )

    def test_severity_order_critical_is_highest(self):
        assert SEVERITY_ORDER["CRITICAL"] < SEVERITY_ORDER["HIGH"]
        assert SEVERITY_ORDER["HIGH"] < SEVERITY_ORDER["MEDIUM"]
        assert SEVERITY_ORDER["MEDIUM"] < SEVERITY_ORDER["LOW"]


class TestHtmlReport:
    def _make_results(self, ports=None):
        return {
            "target": "192.168.1.1",
            "scan_type": "quick",
            "timestamp": "2025-01-01 12:00:00",
            "hosts_up": 1,
            "scan_id": 1,
            "open_ports": ports or [],
        }

    def test_produces_valid_html(self):
        html = build_html_report(self._make_results())
        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "</html>" in html

    def test_contains_target(self):
        html = build_html_report(self._make_results())
        assert "192.168.1.1" in html

    def test_contains_legal_notice(self):
        html = build_html_report(self._make_results())
        assert "authorized" in html.lower()

    def test_risky_port_shown(self):
        ports = [{"port": "6379/tcp", "service": "redis", "product": "", "version": "", "extrainfo": ""}]
        html = build_html_report(self._make_results(ports))
        assert "Redis" in html
        assert "CRITICAL" in html

    def test_no_ports_message(self):
        html = build_html_report(self._make_results([]))
        assert "No open ports" in html

    def test_port_table_present_when_ports_exist(self):
        ports = [{"port": "80/tcp", "service": "http", "product": "nginx", "version": "1.24", "extrainfo": ""}]
        html = build_html_report(self._make_results(ports))
        assert "80/tcp" in html
        assert "nginx" in html
