"""
report.py – Generates a colour-coded HTML health report
           Green / Amber / Red per metric — MSP SLA format
"""

from datetime import datetime, timezone


STATUS_COLOR = {
    "GREEN": "#22c55e",
    "AMBER": "#f59e0b",
    "RED":   "#ef4444",
}

STATUS_BG = {
    "GREEN": "#f0fdf4",
    "AMBER": "#fffbeb",
    "RED":   "#fef2f2",
}

STATUS_ICON = {
    "GREEN": "✔",
    "AMBER": "⚠",
    "RED":   "✖",
}


def _badge(status, text):
    color = STATUS_COLOR.get(status, "#6b7280")
    bg    = STATUS_BG.get(status,    "#f9fafb")
    icon  = STATUS_ICON.get(status,  "?")
    return (
        f'<span class="badge" style="color:{color};background:{bg};'
        f'border:1px solid {color}20">{icon} {text}</span>'
    )


def _metric_row(label, value, status, unit=""):
    color = STATUS_COLOR.get(status, "#6b7280")
    icon  = STATUS_ICON.get(status, "?")
    disp  = f"{value}{unit}" if value is not None else "N/A"
    return f"""
        <tr>
          <td class="metric-label">{label}</td>
          <td class="metric-value">{disp}</td>
          <td style="color:{color};font-weight:700">{icon} {status}</td>
        </tr>"""


def _overall_status(result):
    """Derive overall server status from all sub-checks."""
    statuses = []
    r = result["health"]["resources"]
    statuses += [r["cpu"]["status"], r["ram"]["status"], r["disk"]["status"]]
    statuses.append(result["health"]["http"]["status"])
    statuses.append(result["ssl"]["status"])
    for p in result["ports"]:
        if p["risky"]:
            statuses.append("AMBER")

    if "RED"   in statuses: return "RED"
    if "AMBER" in statuses: return "AMBER"
    return "GREEN"


def _server_card(result):
    name    = result["name"]
    host    = result["host"]
    url     = result["url"]
    h       = result["health"]
    res     = h["resources"]
    http    = h["http"]
    ssl     = result["ssl"]
    ports   = result["ports"]
    overall = _overall_status(result)
    border  = STATUS_COLOR[overall]

    # ── Port table ─────────────────────────────────────────────
    port_rows = ""
    for p in ports:
        state_color = STATUS_COLOR["GREEN"] if p["state"] == "open" else "#9ca3af"
        risky_badge = ' <span style="color:#f59e0b;font-size:11px">⚠ risky</span>' if p["risky"] else ""
        port_rows += f"""
          <tr>
            <td>{p['port']}</td>
            <td>{p['service']}</td>
            <td style="color:{state_color};font-weight:600">{p['state']}{risky_badge}</td>
          </tr>"""

    # ── SSL section ────────────────────────────────────────────
    if ssl["error"]:
        ssl_detail = f'<p style="color:#ef4444">{ssl["error"]}</p>'
    else:
        ssl_detail = f"""
          <table class="metric-table">
            {_metric_row("Days until expiry", ssl["days_left"], ssl["status"], " days")}
            <tr><td class="metric-label">Expires</td><td colspan="2">{ssl["expires"]}</td></tr>
            <tr><td class="metric-label">Issued to</td><td colspan="2">{ssl["subject_cn"]}</td></tr>
            <tr><td class="metric-label">Issuer</td><td colspan="2">{ssl["issuer_o"]}</td></tr>
            <tr><td class="metric-label">TLS Version</td><td colspan="2">{ssl["tls_version"]}</td></tr>
          </table>"""

    # ── HTTP section ───────────────────────────────────────────
    if http["error"]:
        http_detail = f"""
          <table class="metric-table">
            <tr><td class="metric-label">Error</td>
                <td colspan="2" style="color:#ef4444">{http["error"]}</td></tr>
          </table>"""
    else:
        http_detail = f"""
          <table class="metric-table">
            {_metric_row("Response time", http["response_time"], http["status"], "s")}
            <tr><td class="metric-label">HTTP Status</td>
                <td colspan="2">{http["http_code"]}</td></tr>
          </table>"""

    return f"""
    <div class="server-card" style="border-left:5px solid {border}">
      <div class="card-header">
        <div>
          <h2 class="server-name">{name}</h2>
          <span class="server-host"><a href="{url}" target="_blank">{host}</a></span>
        </div>
        <div>{_badge(overall, overall)}</div>
      </div>

      <div class="sections-grid">

        <!-- System Resources -->
        <section>
          <h3 class="section-title">System Resources</h3>
          <table class="metric-table">
            {_metric_row("CPU Usage",  res["cpu"]["value"],  res["cpu"]["status"],  "%")}
            {_metric_row("RAM Usage",  res["ram"]["value"],  res["ram"]["status"],  "%")}
            {_metric_row("Disk Usage", res["disk"]["value"], res["disk"]["status"], "%")}
          </table>
        </section>

        <!-- HTTP Response -->
        <section>
          <h3 class="section-title">HTTP Response</h3>
          {http_detail}
        </section>

        <!-- SSL Certificate -->
        <section>
          <h3 class="section-title">SSL Certificate {_badge(ssl["status"], "")}</h3>
          {ssl_detail}
        </section>

        <!-- Open Ports -->
        <section>
          <h3 class="section-title">Port Scan</h3>
          <table class="metric-table">
            <thead><tr>
              <th>Port</th><th>Service</th><th>State</th>
            </tr></thead>
            <tbody>{port_rows}</tbody>
          </table>
        </section>

      </div>
    </div>"""


def generate_report(results, output_path="health_report.html"):
    now       = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    total     = len(results)
    green_cnt = sum(1 for r in results if _overall_status(r) == "GREEN")
    amber_cnt = sum(1 for r in results if _overall_status(r) == "AMBER")
    red_cnt   = sum(1 for r in results if _overall_status(r) == "RED")

    cards = "\n".join(_server_card(r) for r in results)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Server Health Report – {now}</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Segoe UI', system-ui, sans-serif;
      background: #f1f5f9;
      color: #1e293b;
      padding: 2rem;
    }}
    .report-header {{
      background: #0f172a;
      color: #f8fafc;
      border-radius: 12px;
      padding: 2rem 2.5rem;
      margin-bottom: 2rem;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 1rem;
    }}
    .report-title {{ font-size: 1.6rem; font-weight: 700; letter-spacing: -0.5px; }}
    .report-meta  {{ font-size: 0.85rem; color: #94a3b8; margin-top: 4px; }}
    .summary-pills {{ display: flex; gap: 0.75rem; flex-wrap: wrap; align-items: center; }}
    .pill {{
      padding: 6px 16px; border-radius: 999px;
      font-size: 0.875rem; font-weight: 600;
    }}
    .pill-green {{ background:#16a34a; color:#fff; }}
    .pill-amber {{ background:#d97706; color:#fff; }}
    .pill-red   {{ background:#dc2626; color:#fff; }}
    .pill-total {{ background:#334155; color:#cbd5e1; }}

    .server-card {{
      background: #fff;
      border-radius: 12px;
      padding: 1.75rem 2rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 1px 4px rgba(0,0,0,.07);
    }}
    .card-header {{
      display: flex; justify-content: space-between; align-items: flex-start;
      margin-bottom: 1.5rem; gap: 1rem; flex-wrap: wrap;
    }}
    .server-name {{ font-size: 1.25rem; font-weight: 700; }}
    .server-host {{ font-size: 0.875rem; color: #64748b; }}
    .server-host a {{ color: #3b82f6; text-decoration: none; }}
    .server-host a:hover {{ text-decoration: underline; }}

    .sections-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
      gap: 1.25rem;
    }}
    section {{
      background: #f8fafc;
      border-radius: 8px;
      padding: 1rem 1.25rem;
    }}
    .section-title {{
      font-size: 0.8rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: .06em;
      color: #64748b;
      margin-bottom: 0.75rem;
    }}
    .metric-table {{
      width: 100%; border-collapse: collapse; font-size: 0.875rem;
    }}
    .metric-table th {{
      text-align: left; font-size: 0.78rem; color: #94a3b8;
      padding: 4px 6px; border-bottom: 1px solid #e2e8f0;
    }}
    .metric-table td {{ padding: 5px 6px; border-bottom: 1px solid #f1f5f9; }}
    .metric-label {{ color: #64748b; white-space: nowrap; }}
    .metric-value {{ font-weight: 600; }}

    .badge {{
      display: inline-block;
      padding: 4px 12px;
      border-radius: 6px;
      font-size: 0.8rem;
      font-weight: 700;
    }}
    .footer {{
      text-align: center; color: #94a3b8;
      font-size: 0.8rem; margin-top: 2rem;
    }}
  </style>
</head>
<body>

  <div class="report-header">
    <div>
      <div class="report-title">🖥 Server Health Report</div>
      <div class="report-meta">Generated: {now} &nbsp;·&nbsp; {total} server(s) audited</div>
    </div>
    <div class="summary-pills">
      <span class="pill pill-total">{total} Total</span>
      <span class="pill pill-green">✔ {green_cnt} Healthy</span>
      <span class="pill pill-amber">⚠ {amber_cnt} Warning</span>
      <span class="pill pill-red">✖ {red_cnt} Critical</span>
    </div>
  </div>

  {cards}

  <div class="footer">
    Automated Server Audit &amp; Health Report Generator &nbsp;·&nbsp; Priyanshu Bhardwaj
  </div>

</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
