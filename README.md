# 🖥 Automated Server Audit & Health Report Generator

A Python tool that audits multiple servers simultaneously and auto-generates a **colour-coded HTML health report** (Green / Amber / Red per metric) — replicating the audit format used by MSPs for SLA compliance tracking.

## Features

- ✅ **System Resources** — CPU, RAM, disk usage with threshold-based alerting
- ✅ **HTTP Response** — response time + status code check
- ✅ **SSL Certificate** — expiry countdown, issuer, TLS version
- ✅ **Port Scanning** — via Nmap (falls back to raw socket scan); flags risky open ports
- ✅ **Multi-server** — config-driven; audit unlimited servers in one run
- ✅ **HTML Report** — colour-coded, management-ready, no editing required

## Project Structure

```
server-health-monitor/
├── main.py          # Entry point — orchestrates audits & calls report generator
├── health.py        # CPU/RAM/disk metrics + HTTP response time check
├── scanner.py       # Port scanning (Nmap + socket fallback)
├── ssl_check.py     # SSL/TLS certificate validation & expiry tracking
├── report.py        # Colour-coded HTML report generator
├── config.json      # Target servers & output config
└── requirements.txt
```

## Quick Start

```bash
# 1. Clone
git clone https://github.com/<your-username>/server-health-monitor.git
cd server-health-monitor

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Install Nmap for richer port scan results
# Ubuntu/Debian: sudo apt install nmap
# macOS:         brew install nmap

# 4. Edit config.json — add your servers
# 5. Run
python main.py

# 6. Open health_report.html in your browser
```

## Configuration (`config.json`)

```json
{
  "output_file": "health_report.html",
  "servers": [
    {
      "name": "Production Web Server",
      "host": "yourdomain.com",
      "port": 443,
      "url":  "https://yourdomain.com",
      "scan_ports": [22, 80, 443, 8080, 3306]
    }
  ]
}
```

| Field        | Description                              |
|--------------|------------------------------------------|
| `name`       | Display name in the report               |
| `host`       | Hostname or IP                           |
| `port`       | Port for SSL check (default 443)         |
| `url`        | Full URL for HTTP response check         |
| `scan_ports` | List of ports to scan                    |

## Thresholds

| Metric          | AMBER  | RED    |
|-----------------|--------|--------|
| CPU Usage       | ≥ 70%  | ≥ 90%  |
| RAM Usage       | ≥ 75%  | ≥ 90%  |
| Disk Usage      | ≥ 75%  | ≥ 90%  |
| HTTP Response   | ≥ 1.0s | ≥ 3.0s |
| SSL Days Left   | ≤ 30d  | ≤ 7d   |

## Sample Report

The generated `health_report.html` includes a summary banner showing total/healthy/warning/critical counts, followed by per-server cards with all metrics.

## Requirements

- Python 3.8+
- `nmap` binary (optional but recommended for accurate port scanning)

## Author

**Priyanshu Bhardwaj** — B.Tech CSE (Cybersecurity & Digital Forensics), Galgotias University  
[LinkedIn](https://linkedin.com) | priyanshu8076459493@gmail.com
