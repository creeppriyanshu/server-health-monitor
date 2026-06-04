"""
Automated Server Audit & Health Report Generator
Author: Priyanshu Bhardwaj
"""

import json
from health import check_health
from scanner import scan_ports
from ssl_check import check_ssl
from report import generate_report


def load_config(path="config.json"):
    with open(path, "r") as f:
        return json.load(f)


def audit_server(server):
    name = server["name"]
    host = server["host"]
    port = server.get("port", 443)
    url  = server.get("url", f"https://{host}")

    print(f"\n[*] Auditing: {name} ({host})")

    health  = check_health(host, url)
    ports   = scan_ports(host, server.get("scan_ports", [22, 80, 443, 8080, 3306]))
    ssl     = check_ssl(host, port)

    return {
        "name":   name,
        "host":   host,
        "url":    url,
        "health": health,
        "ports":  ports,
        "ssl":    ssl,
    }


def main():
    config  = load_config()
    servers = config.get("servers", [])

    if not servers:
        print("[!] No servers found in config.json")
        return

    results = [audit_server(s) for s in servers]

    output_file = config.get("output_file", "health_report.html")
    generate_report(results, output_file)
    print(f"\n[+] Report saved → {output_file}")


if __name__ == "__main__":
    main()
