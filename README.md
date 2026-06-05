# Server Health Monitor

A Python tool that audits multiple servers and generates a colour-coded HTML report showing CPU, RAM, disk, HTTP response time, SSL certificate status, and open ports — all in one place.

## What it does

- Checks CPU, RAM, and disk usage on the host machine
- Measures HTTP response time for each target URL
- Validates SSL certificates and shows days until expiry
- Scans specified ports using Nmap (falls back to socket scan if Nmap isn't installed)
- Outputs a single HTML report with Green / Amber / Red status per metric

## Setup

```bash
git clone https://github.com/creeppriyanshu/server-health-monitor.git
cd server-health-monitor
pip install -r requirements.txt
```

Nmap is optional but recommended for better port scan results.
- Linux: `sudo apt install nmap`
- macOS: `brew install nmap`

## Usage

Edit `config.json` to add your servers, then run:

```bash
python main.py
```

Open the generated `health_report.html` in your browser.

## Config example

```json
{
  "output_file": "health_report.html",
  "servers": [
    {
      "name": "My Server",
      "host": "yourdomain.com",
      "port": 443,
      "url": "https://yourdomain.com",
      "scan_ports": [22, 80, 443, 8080, 3306]
    }
  ]
}
```

## Project structure

```
main.py          - entry point
health.py        - CPU, RAM, disk, HTTP checks
scanner.py       - port scanning
ssl_check.py     - SSL certificate validation
report.py        - HTML report generator
config.json      - server list and settings
```

## Requirements

Python 3.8+
