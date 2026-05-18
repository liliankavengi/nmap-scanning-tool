from __future__ import annotations

from typing import Dict, List

RISK_DATABASE: Dict[str, Dict[str, object]] = {
    "21": {
        "name": "FTP",
        "severity": "HIGH",
        "reason": "Plaintext authentication and anonymous access risk.",
        "score": 8,
    },
    "22": {
        "name": "SSH",
        "severity": "MEDIUM",
        "reason": "Potential brute-force target.",
        "score": 6,
    },
    "23": {
        "name": "Telnet",
        "severity": "CRITICAL",
        "reason": "Unencrypted credentials and remote execution risk.",
        "score": 9,
    },
    "25": {
        "name": "SMTP",
        "severity": "MEDIUM",
        "reason": "Open mail relay and spam abuse.",
        "score": 6,
    },
    "139": {
        "name": "NetBIOS",
        "severity": "HIGH",
        "reason": "Legacy Windows sharing and info exposure.",
        "score": 8,
    },
    "445": {
        "name": "SMB",
        "severity": "HIGH",
        "reason": "Ransomware and worm propagation risk.",
        "score": 8,
    },
    "3306": {
        "name": "MySQL",
        "severity": "HIGH",
        "reason": "Database exposed without network controls.",
        "score": 8,
    },
    "3389": {
        "name": "RDP",
        "severity": "HIGH",
        "reason": "Remote desktop access with attack surface.",
        "score": 8,
    },
    "5900": {
        "name": "VNC",
        "severity": "HIGH",
        "reason": "Remote desktop access often lacks authentication.",
        "score": 8,
    },
    "6379": {
        "name": "Redis",
        "severity": "CRITICAL",
        "reason": "Data exposure if unauthenticated and open to network.",
        "score": 9,
    },
    "9200": {
        "name": "Elasticsearch",
        "severity": "CRITICAL",
        "reason": "Unauthenticated data access and cluster control.",
        "score": 9,
    },
    "27017": {
        "name": "MongoDB",
        "severity": "CRITICAL",
        "reason": "Database exposed without authentication.",
        "score": 9,
    },
    "11211": {
        "name": "Memcached",
        "severity": "HIGH",
        "reason": "Amplification and data leakage risk.",
        "score": 7,
    },
}

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}


def assess_risk(open_ports: List[Dict[str, str]]) -> List[Dict[str, object]]:
    findings: List[Dict[str, object]] = []
    for port_entry in open_ports:
        port_number = port_entry["port"].split("/")[0]
        if port_number in RISK_DATABASE:
            data = RISK_DATABASE[port_number].copy()
            data.update(
                {
                    "port": port_number,
                    "service": port_entry.get("service", "unknown"),
                }
            )
            findings.append(data)

    return sorted(findings, key=lambda item: (SEVERITY_ORDER.get(item["severity"], 99), -int(item["score"])))
