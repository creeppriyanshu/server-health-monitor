"""
health.py – CPU, RAM, disk metrics (local) + HTTP response time check
"""

import time
import psutil
import requests


# ── Thresholds ────────────────────────────────────────────────
CPU_WARN   = 70   # %
CPU_CRIT   = 90
RAM_WARN   = 75
RAM_CRIT   = 90
DISK_WARN  = 75
DISK_CRIT  = 90
HTTP_WARN  = 1.0  # seconds
HTTP_CRIT  = 3.0


def _status(value, warn, crit):
    """Return GREEN / AMBER / RED based on thresholds."""
    if value >= crit:
        return "RED"
    if value >= warn:
        return "AMBER"
    return "GREEN"


def check_system_resources():
    """Collect CPU, RAM, disk stats for the machine running the tool."""
    cpu  = psutil.cpu_percent(interval=1)
    ram  = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent

    return {
        "cpu":  {"value": cpu,  "unit": "%", "status": _status(cpu,  CPU_WARN,  CPU_CRIT)},
        "ram":  {"value": ram,  "unit": "%", "status": _status(ram,  RAM_WARN,  RAM_CRIT)},
        "disk": {"value": disk, "unit": "%", "status": _status(disk, DISK_WARN, DISK_CRIT)},
    }


def check_http_response(url, timeout=10):
    """Measure HTTP response time and capture status code."""
    try:
        start = time.time()
        r     = requests.get(url, timeout=timeout, allow_redirects=True)
        elapsed = round(time.time() - start, 3)

        status = _status(elapsed, HTTP_WARN, HTTP_CRIT)
        if r.status_code >= 500:
            status = "RED"
        elif r.status_code >= 400:
            status = "AMBER"

        return {
            "response_time": elapsed,
            "http_code":     r.status_code,
            "status":        status,
            "error":         None,
        }
    except requests.exceptions.ConnectionError:
        return {"response_time": None, "http_code": None, "status": "RED", "error": "Connection refused"}
    except requests.exceptions.Timeout:
        return {"response_time": None, "http_code": None, "status": "RED", "error": "Timeout"}
    except Exception as e:
        return {"response_time": None, "http_code": None, "status": "RED", "error": str(e)}


def check_health(host, url):
    """Combine system resources + HTTP check for a target."""
    resources = check_system_resources()
    http      = check_http_response(url)

    return {
        "resources": resources,
        "http":      http,
    }
