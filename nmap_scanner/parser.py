from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List


def parse_xml_output(xml_data: str, target: str, scan_type: str, scan_id: int) -> Dict[str, object]:
    results: Dict[str, object] = {
        "target": target,
        "scan_type": scan_type,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "open_ports": [],
        "hosts_up": 0,
        "scan_id": scan_id,
        "script_findings": [],
        "raw_xml": xml_data,
    }

    try:
        root = ET.fromstring(xml_data)
    except ET.ParseError:
        return results

    for host in root.findall("host"):
        status = host.find("status")
        if status is not None and status.get("state") == "up":
            results["hosts_up"] += 1

        for script in host.findall("script"):
            results["script_findings"].append({
                "id": script.get("id", ""),
                "output": script.get("output", ""),
                "path": "host",
            })

        ports_el = host.find("ports")
        if ports_el is None:
            continue

        for port_el in ports_el.findall("port"):
            state_el = port_el.find("state")
            if state_el is None or state_el.get("state") != "open":
                continue

            protocol = port_el.get("protocol", "tcp")
            port_id = port_el.get("portid", "0")
            service_el = port_el.find("service")
            service_data = {
                "name": "unknown",
                "product": "",
                "version": "",
                "extrainfo": "",
            }
            if service_el is not None:
                service_data["name"] = service_el.get("name", "unknown")
                service_data["product"] = service_el.get("product", "")
                service_data["version"] = service_el.get("version", "")
                service_data["extrainfo"] = service_el.get("extrainfo", "")

            results["open_ports"].append({
                "port": f"{port_id}/{protocol}",
                "service": service_data["name"],
                "product": service_data["product"],
                "version": service_data["version"],
                "extrainfo": service_data["extrainfo"],
            })

            for script in port_el.findall("script"):
                results["script_findings"].append({
                    "id": script.get("id", ""),
                    "output": script.get("output", ""),
                    "path": f"{port_id}/{protocol}",
                })

    return results
