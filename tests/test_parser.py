"""Tests for the XML output parser."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from nmap_scanner import parse_xml_output

SAMPLE_XML = """<?xml version="1.0"?>
<nmaprun>
  <host>
    <status state="up"/>
    <ports>
      <port protocol="tcp" portid="22">
        <state state="open"/>
        <service name="ssh" product="OpenSSH" version="8.9p1" extrainfo="Ubuntu"/>
      </port>
      <port protocol="tcp" portid="80">
        <state state="open"/>
        <service name="http" product="nginx" version="1.24.0" extrainfo=""/>
      </port>
      <port protocol="tcp" portid="443">
        <state state="closed"/>
        <service name="https"/>
      </port>
    </ports>
  </host>
</nmaprun>"""

EMPTY_XML = """<?xml version="1.0"?>
<nmaprun>
  <host>
    <status state="down"/>
  </host>
</nmaprun>"""

MALFORMED_XML = "this is not xml at all <<<"


class TestParseXmlOutput:
    def test_parses_open_ports(self):
        r = parse_xml_output(SAMPLE_XML, "192.168.1.1", "quick", 1)
        assert len(r["open_ports"]) == 2  # 443 is closed, not included

    def test_excludes_closed_ports(self):
        r = parse_xml_output(SAMPLE_XML, "192.168.1.1", "quick", 1)
        ports = [p["port"] for p in r["open_ports"]]
        assert "443/tcp" not in ports

    def test_port_format(self):
        r = parse_xml_output(SAMPLE_XML, "192.168.1.1", "quick", 1)
        assert r["open_ports"][0]["port"] == "22/tcp"

    def test_full_version_string(self):
        r = parse_xml_output(SAMPLE_XML, "192.168.1.1", "quick", 1)
        ssh = next(p for p in r["open_ports"] if "22" in p["port"])
        assert ssh["product"] == "OpenSSH"
        assert ssh["version"] == "8.9p1"
        assert ssh["extrainfo"] == "Ubuntu"

    def test_hosts_up_count(self):
        r = parse_xml_output(SAMPLE_XML, "192.168.1.1", "quick", 1)
        assert r["hosts_up"] == 1

    def test_host_down(self):
        r = parse_xml_output(EMPTY_XML, "10.0.0.1", "ping_sweep", 1)
        assert r["hosts_up"] == 0
        assert r["open_ports"] == []

    def test_malformed_xml_does_not_raise(self):
        r = parse_xml_output(MALFORMED_XML, "1.2.3.4", "quick", 1)
        assert r["open_ports"] == []

    def test_metadata_fields(self):
        r = parse_xml_output(SAMPLE_XML, "192.168.1.1", "quick", 42)
        assert r["target"] == "192.168.1.1"
        assert r["scan_type"] == "quick"
        assert r["scan_id"] == 42
        assert "timestamp" in r
