"""
scanner.py – Port scanning via Nmap (python-nmap wrapper)
Falls back to a raw socket scan if nmap is unavailable.
"""

import socket

try:
    import nmap
    NMAP_AVAILABLE = True
except ImportError:
    NMAP_AVAILABLE = False


# Common service names for well-known ports
COMMON_SERVICES = {
    21:   "FTP",
    22:   "SSH",
    23:   "Telnet",
    25:   "SMTP",
    53:   "DNS",
    80:   "HTTP",
    110:  "POP3",
    143:  "IMAP",
    443:  "HTTPS",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    6379: "Redis",
    8080: "HTTP-Alt",
    8443: "HTTPS-Alt",
    27017:"MongoDB",
}

# Ports that are typically unexpected / risky when open externally
RISKY_PORTS = {23, 3306, 5432, 6379, 27017, 3389}


def _socket_scan(host, ports, timeout=2):
    """Fallback TCP connect scan using raw sockets."""
    results = []
    for port in ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(timeout)
            connected = s.connect_ex((host, port)) == 0
            s.close()
            results.append({
                "port":    port,
                "state":   "open" if connected else "closed",
                "service": COMMON_SERVICES.get(port, "unknown"),
                "risky":   port in RISKY_PORTS and connected,
            })
        except Exception:
            results.append({
                "port":    port,
                "state":   "error",
                "service": COMMON_SERVICES.get(port, "unknown"),
                "risky":   False,
            })
    return results


def _nmap_scan(host, ports):
    """Nmap-based scan for richer service/version info."""
    nm      = nmap.PortScanner()
    port_str = ",".join(map(str, ports))
    nm.scan(host, port_str, arguments="-sV --open -T4")

    results = []
    for port in ports:
        try:
            info  = nm[host]["tcp"][port]
            state = info["state"]
            svc   = info.get("name") or COMMON_SERVICES.get(port, "unknown")
        except KeyError:
            state = "closed"
            svc   = COMMON_SERVICES.get(port, "unknown")

        results.append({
            "port":    port,
            "state":   state,
            "service": svc,
            "risky":   port in RISKY_PORTS and state == "open",
        })
    return results


def scan_ports(host, ports):
    """
    Scan the given ports on host.
    Uses Nmap if available, otherwise falls back to socket scan.
    """
    if NMAP_AVAILABLE:
        try:
            return _nmap_scan(host, ports)
        except Exception:
            pass  # fall through to socket scan

    return _socket_scan(host, ports)
