# 🔍 Nmap Scanner Tool

A Python-based network scanning tool built to learn:
- Python programming
- Git version control  
- Network security basics
- GitHub workflow

## 🛠️ Features

- **Quick Scan** - Scans top 100 most common ports (fast)
- **Comprehensive Scan** - Scans all 65,535 ports with service detection (thorough)
- **Service Version Detection** - Identifies what's running on each port
- **Scan History** - Tracks all previous scans
- **Results Export** - Saves scan results to text files

## 📋 Prerequisites

- Kali Linux (or any Linux distribution)
- Python 3.6+
- Nmap installed

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/Robertmwata/nmap-scanning-tool.git

# Navigate to directory
cd nmap-scanning-tool

# Install nmap (if not already installed)
sudo apt update && sudo apt install nmap -y

# Run the tool
python3 nmap_scanner.py