from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from .validator import sanitize_filename
from .risk import assess_risk

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Scan Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; line-height: 1.5; margin: 24px; }}
    h1 {{ color: #2f4f4f; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 16px; }}
    th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; }}
    th {{ background: #f2f2f2; }}
    .section {{ margin-bottom: 24px; }}
  </style>
</head>
<body>
  <h1>Scan Report</h1>
  <div class="section">
    <p><strong>Target:</strong> {target}</p>
    <p><strong>Scan Type:</strong> {scan_type}</p>
    <p><strong>Timestamp:</strong> {timestamp}</p>
    <p><strong>Hosts Up:</strong> {hosts_up}</p>
    <p><strong>Open Ports:</strong> {open_ports}</p>
  </div>
  <div class="section">
    <h2>Open Ports</h2>
    <table>
      <thead>
        <tr><th>Port</th><th>Service</th><th>Product</th><th>Version</th><th>Extra Info</th></tr>
      </thead>
      <tbody>
        {port_rows}
      </tbody>
    </table>
  </div>
  <div class="section">
    <h2>Script Findings</h2>
    <table>
      <thead>
        <tr><th>Path</th><th>ID</th><th>Output</th></tr>
      </thead>
      <tbody>
        {script_rows}
      </tbody>
    </table>
  </div>
  <div class="section">
    <h2>Risk Findings</h2>
    <table>
      <thead>
        <tr><th>Port</th><th>Name</th><th>Severity</th><th>Reason</th></tr>
      </thead>
      <tbody>
        {risk_rows}
      </tbody>
    </table>
  </div>
  <div class="section">
    <p><em>Use this report only for authorized security testing and network administration.</em></p>
  </div>
</body>
</html>
"""


def _make_safe_path(target: str, scan_type: str, timestamp: str, scan_dir: Path) -> Path:
    safe = sanitize_filename(target)
    file_name = f"scan_{safe}_{scan_type}_{timestamp}"
    return scan_dir / file_name


def write_json(results: Dict[str, object], path: Path) -> None:
    with open(f"{path}.json", "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in results.items() if k != "raw_xml"}, f, indent=2)


def write_txt(results: Dict[str, object], path: Path) -> None:
    with open(f"{path}.txt", "w", encoding="utf-8") as f:
        f.write("SCAN REPORT\n")
        f.write("=" * 60 + "\n")
        f.write(f"Target   : {results['target']}\n")
        f.write(f"Time     : {results['timestamp']}\n")
        f.write(f"Scan Type: {results['scan_type']}\n")
        f.write(f"Hosts Up : {results['hosts_up']}\n")
        f.write(f"Open Ports: {len(results['open_ports'])}\n\n")
        for port in results["open_ports"]:
            version = " ".join(filter(None, [port["product"], port["version"], port["extrainfo"]]))
            f.write(f"{port['port']:<15} {port['service']:<15} {version}\n")


def write_csv(results: Dict[str, object], path: Path) -> None:
    with open(f"{path}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["port", "service", "product", "version", "extrainfo"])
        writer.writeheader()
        writer.writerows(results["open_ports"])


def write_html(results: Dict[str, object], path: Path) -> None:
    port_rows = "".join(
        f"<tr><td>{item['port']}</td><td>{item['service']}</td><td>{item['product']}</td><td>{item['version']}</td><td>{item['extrainfo']}</td></tr>"
        for item in results["open_ports"]
    )
    script_rows = "".join(
        f"<tr><td>{item['path']}</td><td>{item['id']}</td><td>{item['output']}</td></tr>"
        for item in results.get("script_findings", [])
    )
    html = HTML_TEMPLATE.format(
        target=results["target"],
        scan_type=results["scan_type"],
        timestamp=results["timestamp"],
        hosts_up=results["hosts_up"],
        open_ports=len(results["open_ports"]),
        port_rows=port_rows or "<tr><td colspan=5>No open ports found</td></tr>",
        script_rows=script_rows or "<tr><td colspan=3>No script findings.</td></tr>",
    )
    with open(f"{path}.html", "w", encoding="utf-8") as f:
        f.write(html)


def build_html_report(results: Dict[str, object]) -> str:
    port_rows = "".join(
        f"<tr><td>{item['port']}</td><td>{item['service']}</td><td>{item['product']}</td><td>{item['version']}</td><td>{item['extrainfo']}</td></tr>"
        for item in results["open_ports"]
    )
    script_rows = "".join(
        f"<tr><td>{item['path']}</td><td>{item['id']}</td><td>{item['output']}</td></tr>"
        for item in results.get("script_findings", [])
    )
    risk_findings = assess_risk(results.get("open_ports", []))
    risk_rows = "".join(
        f"<tr><td>{item['port']}</td><td>{item['name']}</td><td>{item['severity']}</td><td>{item['reason']}</td></tr>"
        for item in risk_findings
    )
    return HTML_TEMPLATE.format(
        target=results["target"],
        scan_type=results["scan_type"],
        timestamp=results["timestamp"],
        hosts_up=results["hosts_up"],
        open_ports=len(results["open_ports"]),
        port_rows=port_rows or "<tr><td colspan=5>No open ports found</td></tr>",
        script_rows=script_rows or "<tr><td colspan=3>No script findings.</td></tr>",
        risk_rows=risk_rows or "<tr><td colspan=4>No risk findings.</td></tr>",
    )


def save_scan_report(results: Dict[str, object], scan_dir: Path) -> List[Path]:
    timestamp = results.get("timestamp", "unknown").replace(" ", "_").replace("-", "").replace(":", "")
    base_path = _make_safe_path(results["target"], results["scan_type"], timestamp, scan_dir)
    write_json(results, base_path)
    write_txt(results, base_path)
    write_csv(results, base_path)
    write_html(results, base_path)
    return [base_path.with_suffix(suffix) for suffix in [".json", ".txt", ".csv", ".html"]]


def export_master_report(history: List[Dict[str, object]], scan_dir: Path) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = scan_dir / f"master_report_{timestamp}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)
    return path
