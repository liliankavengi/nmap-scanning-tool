from __future__ import annotations

import ipaddress
import re
from typing import Tuple

DOMAIN_RE = re.compile(
    r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}$"
)
PORT_SPEC_RE = re.compile(r"^\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*$")
INVALID_FILENAME_CHARS = re.compile(r"[\\/:*?\"<>|]")


def validate_target(target: str) -> bool:
    if not target or len(target) > 255:
        return False

    try:
        ipaddress.ip_network(target, strict=False)
        return True
    except ValueError:
        pass

    if DOMAIN_RE.match(target):
        return True

    return False


def validate_ports(port_spec: str) -> Tuple[bool, str]:
    if not port_spec:
        return False, "Port specification is empty."
    normalized = port_spec.strip()
    if not PORT_SPEC_RE.match(normalized):
        return False, "Port specification contains invalid characters."

    for part in normalized.split(","):
        if "-" in part:
            start, end = part.split("-", 1)
            if not (start.isdigit() and end.isdigit()):
                return False, "Port range must contain digits only."
            start_port = int(start)
            end_port = int(end)
            if start_port < 1 or end_port > 65535:
                return False, "Port range must be within 1-65535."
            if start_port > end_port:
                return False, "start > end."
        else:
            if not part.isdigit():
                return False, "Ports must be numeric."
            port = int(part)
            if port < 1 or port > 65535:
                return False, "Port must be within 1-65535."

    return True, ""


def sanitize_filename(target: str) -> str:
    return INVALID_FILENAME_CHARS.sub("_", target).strip("._-") or "scan"
