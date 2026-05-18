from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

DEFAULT_CONFIG: Dict[str, Any] = {
    "scan_dir": "scans",
    "history_file": "scans/history.json",
    "default_timing": "T4",
    "quick_timeout": 60,
    "comprehensive_timeout": 600,
    "stealth_timeout": 90,
    "udp_timeout": 900,
    "vuln_timeout": 900,
    "custom_timeout": 300,
    "udp_top_ports": 200,
}


def load_config(path: Path = Path("config.yaml")) -> Dict[str, Any]:
    if not path.exists():
        return DEFAULT_CONFIG.copy()

    try:
        import yaml
    except ImportError:
        return DEFAULT_CONFIG.copy()

    try:
        with open(path, "r", encoding="utf-8") as config_file:
            data = yaml.safe_load(config_file) or {}
            merged = DEFAULT_CONFIG.copy()
            merged.update({k: v for k, v in data.items() if k in merged})
            return merged
    except Exception:
        return DEFAULT_CONFIG.copy()
