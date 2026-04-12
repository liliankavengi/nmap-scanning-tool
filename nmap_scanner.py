#!/usr/bin/env python3
"""
██████╗ ██████╗ ███╗   ███╗ █████╗ ██████╗     ███████╗ ██████╗ █████╗ ███╗   ██╗███╗   ██╗███████╗██████╗ 
██╔══██╗██╔══██╗████╗ ████║██╔══██╗██╔══██╗    ██╔════╝██╔════╝██╔══██╗████╗  ██║████╗  ██║██╔════╝██╔══██╗
██████╔╝██████╔╝██╔████╔██║███████║██████╔╝    ███████╗██║     ███████║██╔██╗ ██║██╔██╗ ██║█████╗  ██████╔╝
██╔═══╝ ██╔══██╗██║╚██╔╝██║██╔══██║██╔══██╗    ╚════██║██║     ██╔══██║██║╚██╗██║██║╚██╗██║██╔══╝  ██╔══██╗
██║     ██║  ██║██║ ╚═╝ ██║██║  ██║██████╔╝    ███████║╚██████╗██║  ██║██║ ╚████║██║ ╚████║███████╗██║  ██║
╚═╝     ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝╚═════╝     ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝
                                                                                                         
Author: Robert Mwatuwa | Version: 2.0.0 | Learning Edition
"""

import subprocess
import sys
import os
from datetime import datetime
import json
import time
from pathlib import Path

class Colors:
    """ANSI color codes for terminal styling"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class CyberScanner:
    """
    Advanced Network Scanner with cool visual effects
    """
    
    def __init__(self):
        self.scan_history = []
        self.version = "2.0.0"
        self.scan_count = 0
        self.scans_dir = Path("scans")
        self.scans_dir.mkdir(exist_ok=True)
        
    def print_banner(self):
        """Display an awesome animated banner"""
        banner = f"""
{Colors.CYAN}╔══════════════════════════════════════════════════════════════════╗
║                         {Colors.BOLD}🛸 CYBER SCANNER 🛸{Colors.END}{Colors.CYAN}                          ║
║                    Advanced Network Intelligence                         ║
╚══════════════════════════════════════════════════════════════════╝{Colors.END}
        """
        print(banner)
        time.sleep(0.5)
        
    def loading_animation(self, message, duration=1):
        """Cool loading animation"""
        chars = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
        for i in range(int(duration * 10)):
            sys.stdout.write(f'\r{Colors.CYAN}{chars[i % len(chars)]} {message}{Colors.END}')
            sys.stdout.flush()
            time.sleep(0.1)
        print("\r" + " " * 50 + "\r", end="")
        
    def check_nmap_installed(self):
        """Check if nmap is installed with style"""
        try:
            result = subprocess.run(['nmap', '--version'], 
                                  capture_output=True, 
                                  text=True)
            
            if result.returncode == 0:
                print(f"{Colors.GREEN}✓{Colors.END} {Colors.BOLD}Nmap detected!{Colors.END}")
                first_line = result.stdout.split('\n')[0]
                print(f"  {Colors.CYAN}➜{Colors.END} {first_line}")
                return True
            else:
                print(f"{Colors.RED}✗{Colors.END} {Colors.BOLD}Nmap not found!{Colors.END}")
                return False
                
        except FileNotFoundError:
            print(f"""
{Colors.RED}╔════════════════════════════════════════╗
║  ⚠️  NMAP IS NOT INSTALLED!            ║
╚════════════════════════════════════════╝{Colors.END}
{Colors.YELLOW}📦 Install with:{Colors.END}
  • Ubuntu/Debian: {Colors.CYAN}sudo apt install nmap{Colors.END}
  • MacOS: {Colors.CYAN}brew install nmap{Colors.END}
  • Other: {Colors.CYAN}https://nmap.org/download.html{Colors.END}
            """)
            return False
    
    def quick_scan(self, target):
        """Perform a rapid port scan"""
        print(f"\n{Colors.BLUE}⚡ QUICK ASSESSMENT{Colors.END}")
        print(f"{Colors.CYAN}🎯 Target:{Colors.END} {target}")
        print(f"{Colors.CYAN}🔍 Mode:{Colors.END} Top 100 ports (Fast scan)")
        
        self.loading_animation(f"Scanning {target}...", 2)
        
        cmd = ['nmap', '-F', '-T4', '--open', target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        return self.parse_results(result.stdout, target, "quick")
    
    def comprehensive_scan(self, target):
        """Deep dive scan with service detection"""
        print(f"\n{Colors.YELLOW}🔬 COMPREHENSIVE ANALYSIS{Colors.END}")
        print(f"{Colors.CYAN}🎯 Target:{Colors.END} {target}")
        print(f"{Colors.CYAN}🔍 Mode:{Colors.END} All ports + Service detection")
        print(f"{Colors.YELLOW}⏱️  Estimated time:{Colors.END} 2-5 minutes")
        
        self.loading_animation("Initializing deep scan...", 1)
        
        cmd = ['nmap', '-p-', '-sV', '-sC', '-O', '--open', target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        return self.parse_results(result.stdout, target, "comprehensive")
    
    def stealth_scan(self, target):
        """Stealth SYN scan (requires sudo)"""
        print(f"\n{Colors.RED}🥷 STEALTH MODE{Colors.END}")
        print(f"{Colors.CYAN}🎯 Target:{Colors.END} {target}")
        print(f"{Colors.YELLOW}⚠️  Requires sudo privileges{Colors.END}")
        
        cmd = ['sudo', 'nmap', '-sS', '-T4', '-F', target]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        return self.parse_results(result.stdout, target, "stealth")
    
    def parse_results(self, nmap_output, target, scan_type):
        """Parse and structure scan results"""
        results = {
            'target': target,
            'scan_type': scan_type,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'open_ports': [],
            'raw_output': nmap_output,
            'scan_id': self.scan_count + 1
        }
        
        lines = nmap_output.split('\n')
        
        for line in lines:
            if '/tcp' in line and 'open' in line:
                parts = line.split()
                port_info = {
                    'port': parts[0],
                    'service': parts[2] if len(parts) > 2 else "unknown",
                    'version': parts[3] if len(parts) > 3 else ""
                }
                results['open_ports'].append(port_info)
        
        self.scan_history.append(results)
        self.scan_count += 1
        
        return results
    
    def display_results(self, results):
        """Display results with cool formatting"""
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.GREEN}📊 SCAN INTELLIGENCE REPORT{Colors.END}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.END}")
        
        print(f"{Colors.BOLD}🎯 Target:{Colors.END} {results['target']}")
        print(f"{Colors.BOLD}🕐 Time:{Colors.END} {results['timestamp']}")
        print(f"{Colors.BOLD}🔬 Scan Type:{Colors.END} {results['scan_type'].upper()}")
        print(f"{Colors.BOLD}🔓 Open Ports:{Colors.END} {len(results['open_ports'])}")
        
        if results['open_ports']:
            print(f"\n{Colors.GREEN}┌─── OPEN PORTS FOUND ───┐{Colors.END}")
            for port in results['open_ports']:
                service_icon = "🌐" if "http" in port['service'] else "🔌" if "ssh" in port['service'] else "📡"
                print(f"{Colors.CYAN}│{Colors.END} {service_icon} {Colors.BOLD}{port['port']}{Colors.END}")
                print(f"{Colors.CYAN}│{Colors.END}   └─ {port['service']} {port['version']}")
        else:
            print(f"\n{Colors.YELLOW}⚠️  No open ports detected or host is down{Colors.END}")
        
        print(f"{Colors.CYAN}{'═' * 70}{Colors.END}")
        
        # Risk assessment
        risk_level = self.assess_risk(results['open_ports'])
        print(f"{Colors.BOLD}📈 Risk Assessment:{Colors.END} {risk_level}")
        
    def assess_risk(self, open_ports):
        """Simple risk assessment based on open ports"""
        dangerous_ports = ['22', '23', '3389', '5900', '445', '139']
        for port in open_ports:
            if port['port'].split('/')[0] in dangerous_ports:
                return f"{Colors.RED}⚠️  HIGH - Sensitive services exposed{Colors.END}"
        
        if len(open_ports) > 20:
            return f"{Colors.YELLOW}⚠️  MEDIUM - Many open ports{Colors.END}"
        elif len(open_ports) > 0:
            return f"{Colors.GREEN}✓ LOW - Minimal exposure{Colors.END}"
        else:
            return f"{Colors.CYAN}ℹ️  No services detected{Colors.END}"
    
    def save_results(self, results):
        """Save results in multiple formats"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save as JSON
        json_file = self.scans_dir / f"scan_{results['target']}_{timestamp}.json"
        with open(json_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Save as Text
        txt_file = self.scans_dir / f"scan_{results['target']}_{timestamp}.txt"
        with open(txt_file, 'w') as f:
            f.write(f"SCAN REPORT - Generated by Cyber Scanner\n")
            f.write(f"{'='*60}\n")
            f.write(f"Target: {results['target']}\n")
            f.write(f"Time: {results['timestamp']}\n")
            f.write(f"Scan Type: {results['scan_type']}\n")
            f.write(f"Open Ports Found: {len(results['open_ports'])}\n")
            f.write(f"\n{results['raw_output']}\n")
        
        print(f"\n{Colors.GREEN}💾 Results saved:{Colors.END}")
        print(f"  • JSON: {json_file}")
        print(f"  • Text: {txt_file}")
        
        return str(json_file)
    
    def show_history(self):
        """Display scan history with statistics"""
        if not self.scan_history:
            print(f"\n{Colors.YELLOW}📭 No scan history yet. Run your first scan!{Colors.END}")
            return
        
        print(f"\n{Colors.CYAN}{'═' * 70}{Colors.END}")
        print(f"{Colors.BOLD}📜 SCAN HISTORY ARCHIVE{Colors.END}")
        print(f"{Colors.CYAN}{'═' * 70}{Colors.END}")
        
        total_ports = 0
        for i, scan in enumerate(self.scan_history, 1):
            total_ports += len(scan['open_ports'])
            print(f"\n{Colors.GREEN}[{i}]{Colors.END} {Colors.BOLD}{scan['timestamp']}{Colors.END}")
            print(f"  {Colors.CYAN}➜{Colors.END} Target: {scan['target']}")
            print(f"  {Colors.CYAN}➜{Colors.END} Type: {scan['scan_type'].upper()}")
            print(f"  {Colors.CYAN}➜{Colors.END} Open Ports: {len(scan['open_ports'])}")
        
        print(f"\n{Colors.CYAN}{'─' * 70}{Colors.END}")
        print(f"{Colors.BOLD}📊 Statistics:{Colors.END}")
        print(f"  • Total scans: {len(self.scan_history)}")
        print(f"  • Total open ports discovered: {total_ports}")
        print(f"  • Average ports/scan: {total_ports/len(self.scan_history):.1f}")
    
    def export_report(self):
        """Export all scans to a master report"""
        if not self.scan_history:
            print(f"{Colors.YELLOW}No scans to export{Colors.END}")
            return
        
        report_file = self.scans_dir / f"master_report_{datetime.now().strftime('%Y%m%d')}.json"
        with open(report_file, 'w') as f:
            json.dump(self.scan_history, f, indent=2)
        
        print(f"\n{Colors.GREEN}📄 Master report exported: {report_file}{Colors.END}")


def main():
    scanner = CyberScanner()
    scanner.print_banner()
    
    # Check for nmap
    if not scanner.check_nmap_installed():
        sys.exit(1)
    
    # Interactive menu with cool styling
    while True:
        print(f"\n{Colors.CYAN}{'─' * 50}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.YELLOW}🎮 MAIN COMMAND CENTER{Colors.END}")
        print(f"{Colors.CYAN}{'─' * 50}{Colors.END}")
        print(f"{Colors.GREEN}1.{Colors.END} ⚡ Quick Scan (Fast)")
        print(f"{Colors.GREEN}2.{Colors.END} 🔬 Comprehensive Scan (Deep)")
        print(f"{Colors.GREEN}3.{Colors.END} 🥷 Stealth Scan (SYN)")
        print(f"{Colors.GREEN}4.{Colors.END} 📜 View History")
        print(f"{Colors.GREEN}5.{Colors.END} 📊 Export Report")
        print(f"{Colors.GREEN}6.{Colors.END} 🚪 Exit")
        
        choice = input(f"\n{Colors.BOLD}👉 Select operation{Colors.END} (1-6): ").strip()
        
        if choice == '6':
            print(f"\n{Colors.GREEN}👋 Stay secure! Exiting...{Colors.END}\n")
            break
        
        elif choice == '4':
            scanner.show_history()
            continue
            
        elif choice == '5':
            scanner.export_report()
            continue
        
        elif choice in ['1', '2', '3']:
            target = input(f"{Colors.BOLD}🎯 Enter target{Colors.END} (IP or domain): ").strip()
            
            if not target:
                print(f"{Colors.RED}❌ Invalid target!{Colors.END}")
                continue
            
            # Run appropriate scan
            if choice == '1':
                results = scanner.quick_scan(target)
            elif choice == '2':
                results = scanner.comprehensive_scan(target)
            else:
                results = scanner.stealth_scan(target)
            
            # Display and save results
            scanner.display_results(results)
            
            save_choice = input(f"\n{Colors.BOLD}💾 Save results?{Colors.END} (y/n): ").lower()
            if save_choice == 'y':
                scanner.save_results(results)
                
        else:
            print(f"{Colors.RED}❌ Invalid choice! Please select 1-6{Colors.END}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}⚠️ Scan interrupted by user{Colors.END}")
        sys.exit(0)