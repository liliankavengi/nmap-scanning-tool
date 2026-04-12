#!/usr/bin/env python3
"""
Nmap Scanner Tool - Learning Edition
Author: Robert Mwatuwa
Purpose: Learn Python, Git, and Network Scanning
"""

import subprocess  # Allows us to run system commands like 'nmap'
import sys         # For system-specific parameters and functions
from datetime import datetime  # For timestamps on our scans

class SimpleNmapScanner:
    """
    A class to organize our scanning functions
    Think of this as a blueprint for our scanner
    """
    
    def __init__(self):
        """
        This is the constructor - runs when we create a new scanner object
        self refers to the instance of the class
        """
        self.scan_history = []  # Empty list to store past scans
        self.version = "1.0.0"
        
    def check_nmap_installed(self):
        """
        Check if nmap is installed on the system
        Returns True if installed, False if not
        """
        try:
            # Run 'nmap --version' and capture output
            # capture_output=True means we can read what nmap prints
            result = subprocess.run(['nmap', '--version'], 
                                  capture_output=True, 
                                  text=True)
            
            # If nmap runs without error, it's installed
            if result.returncode == 0:
                print("[✓] Nmap is installed!")
                # Print first line of version info
                first_line = result.stdout.split('\n')[0]
                print(f"    {first_line}")
                return True
            else:
                print("[✗] Nmap not found!")
                return False
                
        except FileNotFoundError:
            print("[✗] Nmap is not installed!")
            print("    Install it with: sudo apt install nmap")
            return False
    
    def quick_scan(self, target):
        """
        Perform a quick scan on common ports
        target: IP address or hostname (like 'google.com' or '192.168.1.1')
        """
        print(f"\n[*] Starting QUICK scan on {target}")
        print("[*] Scanning top 100 most common ports...")
        
        # Build the nmap command as a list of arguments
        # -F = Fast scan (top 100 ports)
        # -T4 = Faster timing template
        cmd = ['nmap', '-F', '-T4', target]
        
        # Run the command and capture output
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Parse the results to make them readable
        return self.parse_results(result.stdout, target)
    
    def comprehensive_scan(self, target):
        """
        Deep scan with service version detection
        This takes longer but gives more info
        """
        print(f"\n[*] Starting COMPREHENSIVE scan on {target}")
        print("[*] This will take several minutes...")
        print("[*] Scanning ALL ports and detecting services")
        
        # -p- = All ports (1-65535)
        # -sV = Detect service versions
        # -sC = Run default scripts
        cmd = ['nmap', '-p-', '-sV', '-sC', target]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        return self.parse_results(result.stdout, target)
    
    def parse_results(self, nmap_output, target):
        """
        Take raw nmap output and extract important information
        """
        results = {
            'target': target,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'open_ports': [],
            'raw_output': nmap_output
        }
        
        # Split output into lines for processing
        lines = nmap_output.split('\n')
        
        # Look for lines containing open ports
        for line in lines:
            # Typical nmap port line: "22/tcp open  ssh"
            if '/tcp' in line and 'open' in line:
                parts = line.split()
                port_info = {
                    'port': parts[0],      # e.g., "22/tcp"
                    'service': parts[2] if len(parts) > 2 else "unknown"
                }
                results['open_ports'].append(port_info)
        
        # Save to history
        self.scan_history.append(results)
        
        return results
    
    def display_results(self, results):
        """
        Pretty print the scan results
        """
        print("\n" + "="*60)
        print("📊 SCAN RESULTS")
        print("="*60)
        print(f"Target: {results['target']}")
        print(f"Time:   {results['timestamp']}")
        print(f"Open Ports Found: {len(results['open_ports'])}")
        
        if results['open_ports']:
            print("\n🔓 OPEN PORTS:")
            print("-" * 40)
            for port in results['open_ports']:
                print(f"  • {port['port']} - {port['service']}")
        else:
            print("\n  No open ports found or host might be down")
        
        print("="*60)
    
    def save_to_file(self, results, filename=None):
        """
        Save results to a text file in the scans folder
        """
        if filename is None:
            # Create filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scans/scan_{results['target']}_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write(f"Scan Report\n")
            f.write(f"="*50 + "\n")
            f.write(f"Target: {results['target']}\n")
            f.write(f"Time: {results['timestamp']}\n")
            f.write(f"Open Ports: {len(results['open_ports'])}\n")
            f.write(f"\n{results['raw_output']}\n")
        
        print(f"\n[✓] Results saved to: {filename}")
        return filename
    
    def show_history(self):
        """
        Display previous scan history
        """
        if not self.scan_history:
            print("\n[!] No scan history yet. Run a scan first!")
            return
        
        print("\n" + "="*60)
        print("📜 SCAN HISTORY")
        print("="*60)
        
        for i, scan in enumerate(self.scan_history, 1):
            print(f"\n{i}. {scan['timestamp']}")
            print(f"   Target: {scan['target']}")
            print(f"   Open Ports: {len(scan['open_ports'])}")


def main():
    """
    Main function - this runs when you execute the script
    """
    print("""
    ╔═══════════════════════════════════════╗
    ║     Nmap Scanner Tool - v1.0          ║
    ║     Created by: Robert Mwatua        ║
    ╚═══════════════════════════════════════╝
    """)
    
    # Create an instance of our scanner
    scanner = SimpleNmapScanner()
    
    # First, check if nmap is installed
    if not scanner.check_nmap_installed():
        print("\n[!] Please install nmap first:")
        print("    sudo apt update && sudo apt install nmap")
        sys.exit(1)
    
    # Interactive menu
    while True:
        print("\n" + "─"*40)
        print("📌 MAIN MENU")
        print("─"*40)
        print("1. Quick Scan (Fast - Top 100 ports)")
        print("2. Comprehensive Scan (Slow - All ports)")
        print("3. View Scan History")
        print("4. Exit")
        
        choice = input("\n👉 Select option (1-4): ")
        
        if choice == '4':
            print("\n[✓] Goodbye! Happy hacking! 🚀")
            break
            
        elif choice == '3':
            scanner.show_history()
            continue
            
        elif choice in ['1', '2']:
            # Get target from user
            target = input("Enter target (IP or domain): ").strip()
            
            if not target:
                print("[!] Please enter a valid target")
                continue
            
            # Run appropriate scan
            if choice == '1':
                results = scanner.quick_scan(target)
            else:
                results = scanner.comprehensive_scan(target)
            
            # Display results
            scanner.display_results(results)
            
            # Ask to save
            save_choice = input("\n💾 Save results to file? (y/n): ").lower()
            if save_choice == 'y':
                scanner.save_to_file(results)
                
        else:
            print("[!] Invalid choice. Please select 1-4")


# This is the entry point - only runs if script is executed directly
if __name__ == "__main__":
    main()