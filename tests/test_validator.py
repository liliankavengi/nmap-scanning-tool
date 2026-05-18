"""Tests for input validation functions."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from nmap_scanner import validate_target, validate_ports, sanitize_filename


class TestValidateTarget:
    def test_valid_ipv4(self):
        assert validate_target("192.168.1.1") is True

    def test_valid_ipv4_cidr(self):
        assert validate_target("10.0.0.0/24") is True

    def test_valid_ipv6(self):
        assert validate_target("::1") is True

    def test_valid_domain(self):
        assert validate_target("example.com") is True

    def test_valid_subdomain(self):
        assert validate_target("scan.target.example.org") is True

    def test_invalid_empty(self):
        assert validate_target("") is False

    def test_invalid_shell_injection(self):
        assert validate_target("192.168.1.1; rm -rf /") is False

    def test_invalid_backtick(self):
        assert validate_target("`id`") is False

    def test_invalid_pipe(self):
        assert validate_target("host.com | cat /etc/passwd") is False

    def test_invalid_random_string(self):
        assert validate_target("not_a_valid_target!!!") is False

    def test_valid_class_b_cidr(self):
        assert validate_target("172.16.0.0/16") is True


class TestValidatePorts:
    def test_single_port(self):
        ok, _ = validate_ports("80")
        assert ok is True

    def test_comma_list(self):
        ok, _ = validate_ports("22,80,443")
        assert ok is True

    def test_range(self):
        ok, _ = validate_ports("1-1000")
        assert ok is True

    def test_mixed(self):
        ok, _ = validate_ports("22,80-90,443")
        assert ok is True

    def test_empty(self):
        ok, err = validate_ports("")
        assert ok is False
        assert "empty" in err.lower()

    def test_port_zero(self):
        ok, err = validate_ports("0")
        assert ok is False

    def test_port_too_high(self):
        ok, err = validate_ports("65536")
        assert ok is False

    def test_reversed_range(self):
        ok, err = validate_ports("1000-80")
        assert ok is False
        assert "start > end" in err

    def test_invalid_chars(self):
        ok, _ = validate_ports("80; rm -rf /")
        assert ok is False

    def test_letters(self):
        ok, _ = validate_ports("http")
        assert ok is False


class TestSanitizeFilename:
    def test_cidr_slash(self):
        assert "/" not in sanitize_filename("10.0.0.0/24")

    def test_colon(self):
        assert ":" not in sanitize_filename("::1")

    def test_asterisk(self):
        assert "*" not in sanitize_filename("*.example.com")

    def test_normal_target(self):
        assert sanitize_filename("192.168.1.1") == "192.168.1.1"
