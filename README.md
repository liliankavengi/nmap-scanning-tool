# Nmap Scanning Tool

A Python-based network scanner that wraps `nmap` with improved validation, XML parsing, report export, risk assessment, and a scriptable CLI.

## Features

- Quick scan, comprehensive scan, stealth scan, UDP scan, ping sweep, vulnerability scan, OS detection, and custom port scan
- XML-based result parsing with stable machine-readable outputs
- Input validation for IP addresses, CIDR ranges, and domains
- Subprocess timeouts and visible `nmap` stderr output
- Persistent scan history in `scans/history.json`
- Export reports in JSON, TXT, CSV, and HTML formats
- Risk assessment with severity scoring and explanation
- Batch scanning of multiple targets via CLI
- Configurable defaults using `config.yaml`
- Windows-compatible execution with platform-aware scan behavior

## Prerequisites

- Python 3.8+
- `nmap` installed and available on `PATH`
- Optional Python dependencies: `PyYAML`, `pytest`

## Installation

```bash
git clone https://github.com/Robertmwatua/nmap-scanning-tool.git
cd nmap-scanning-tool
python -m pip install -r requirements.txt
```

### Install nmap

- Linux: `sudo apt install nmap`
- macOS: `brew install nmap`
- Windows: Download from https://nmap.org/download.html and add to PATH

## Usage

Run the interactive mode:

```bash
python nmap_scanner.py
```

Run a single scan from the CLI:

```bash
python nmap_scanner.py --target 192.168.1.1 --scan-type comprehensive --save
```

Run multiple targets in batch:

```bash
python nmap_scanner.py --targets 192.168.1.1,example.com --scan-type quick --save
```

Run a custom port scan:

```bash
python nmap_scanner.py --target example.com --scan-type custom --ports 22,80,443 --save
```

Specify scan timing:

```bash
python nmap_scanner.py --target 10.0.0.1 --scan-type udp --timing T3 --save
```

## Interactive menu

When running `python nmap_scanner.py` without CLI options, the tool shows an interactive menu with these scan modes:

- Quick scan — fast top 100 port scan
- Comprehensive scan — full TCP port scan with service detection
- Stealth scan — SYN scan, may require elevated privileges
- UDP scan — top UDP port discovery
- Ping sweep — host discovery for CIDR targets
- Vulnerability scan — NSE `vuln` script checks
- Custom port scan — user-defined port list
- OS detection — fingerprint remote operating systems
- View history — read past scan results from `scans/history.json`
- Export master report — save the current scan history to JSON

## Report output

Saved scan results are written to the configured `scan_dir` (default: `scans`).
Each save produces a set of files such as:

- `scan_<target>_<scan_type>_<timestamp>.json`
- `scan_<target>_<scan_type>_<timestamp>.txt`
- `scan_<target>_<scan_type>_<timestamp>.csv`
- `scan_<target>_<scan_type>_<timestamp>.html`

For example:

```bash
scans/scan_example.com_quick_20250501_120000.html
```

## Configuration

Defaults are stored in `config.yaml`:

```yaml
scan_dir: scans
history_file: scans/history.json
default_timing: T4
quick_timeout: 60
comprehensive_timeout: 600
stealth_timeout: 90
udp_timeout: 900
vuln_timeout: 900
custom_timeout: 300
udp_top_ports: 200
```

## Testing

Run the test suite with pytest:

```bash
python -m pytest -q
```
