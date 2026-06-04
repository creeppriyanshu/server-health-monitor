"""
ssl_check.py – SSL/TLS certificate validation and expiry tracking
"""

import ssl
import socket
from datetime import datetime, timezone


EXPIRY_WARN_DAYS = 30
EXPIRY_CRIT_DAYS = 7


def check_ssl(host, port=443, timeout=10):
    """
    Connect to host:port, retrieve the TLS certificate, and evaluate:
      - Validity (not expired)
      - Days until expiry
      - Issuer / Subject
      - TLS version
    """
    try:
        ctx = ssl.create_default_context()
        conn = ctx.wrap_socket(
            socket.create_connection((host, port), timeout=timeout),
            server_hostname=host,
        )
        cert = conn.getpeercert()
        tls_version = conn.version()
        conn.close()

        not_after_str = cert.get("notAfter", "")
        not_after = datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        days_left = (not_after - datetime.now(timezone.utc)).days

        if days_left <= EXPIRY_CRIT_DAYS:
            status = "RED"
        elif days_left <= EXPIRY_WARN_DAYS:
            status = "AMBER"
        else:
            status = "GREEN"

        # Extract CN from subject
        subject = dict(x[0] for x in cert.get("subject", []))
        issuer  = dict(x[0] for x in cert.get("issuer",  []))

        return {
            "valid":       True,
            "days_left":   days_left,
            "expires":     not_after_str,
            "subject_cn":  subject.get("commonName", host),
            "issuer_o":    issuer.get("organizationName", "Unknown"),
            "tls_version": tls_version,
            "status":      status,
            "error":       None,
        }

    except ssl.SSLCertVerificationError as e:
        return _ssl_error(f"Certificate verification failed: {e}")
    except ssl.SSLError as e:
        return _ssl_error(f"SSL error: {e}")
    except socket.timeout:
        return _ssl_error("Connection timed out")
    except ConnectionRefusedError:
        return _ssl_error("Connection refused")
    except Exception as e:
        return _ssl_error(str(e))


def _ssl_error(msg):
    return {
        "valid":       False,
        "days_left":   None,
        "expires":     None,
        "subject_cn":  None,
        "issuer_o":    None,
        "tls_version": None,
        "status":      "RED",
        "error":       msg,
    }
