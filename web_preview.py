"""Lightweight HTTP web preview for the Robust User Data Importer MVP."""

import argparse
import contextlib
import html
import io
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from core.cart import display_users, import_users, read_users, validate_user

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "users.txt"
OUTPUT_FILE = BASE_DIR / "output" / "imported_users.txt"


def capture_call(func, *args):
    """Run a CLI function and return its printed output."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        func(*args)
    return buffer.getvalue().strip()


def parse_imported_rows(output_path):
    """Return parsed (id, name, email) tuples from the output file."""
    lines = read_users(str(output_path))
    if not lines:
        return []
    rows = []
    for line in lines:
        parts = [part.strip() for part in line.split(",")]
        if len(parts) == 3:
            rows.append((parts[0], parts[1], parts[2]))
    return rows


def evaluate_input_records(input_path):
    """Validate every record in the input file without mutating files."""
    records = read_users(str(input_path))
    if not records:
        return [], []
    valid = []
    invalid = []
    for idx, record in enumerate(records, start=1):
        try:
            valid.append((idx, validate_user(record)))
        except ValueError as err:
            invalid.append((idx, record, str(err)))
    return valid, invalid


def render_page(action_log="", status_message="", status_kind="info"):
    """Render the responsive HTML preview page."""
    valid_preview, invalid_preview = evaluate_input_records(INPUT_FILE)
    imported_rows = parse_imported_rows(OUTPUT_FILE)
    raw_input = INPUT_FILE.read_text(encoding="utf-8") if INPUT_FILE.exists() else ""

    status_banner = ""
    if status_message:
        status_banner = (
            f'<div class="banner {html.escape(status_kind)}">'
            f"{html.escape(status_message)}</div>"
        )

    imported_table_rows = "".join(
        f"<tr><td>{html.escape(uid)}</td>"
        f"<td>{html.escape(name)}</td>"
        f"<td>{html.escape(email)}</td></tr>"
        for uid, name, email in imported_rows
    )
    if not imported_table_rows:
        imported_table_rows = (
            '<tr><td colspan="3" class="muted">'
            "No imported users yet. Click Import User Data to process data/users.txt."
            "</td></tr>"
        )

    invalid_items = "".join(
        f"<li><code>#{idx}</code> <strong>{html.escape(rec)}</strong> &mdash; "
        f"{html.escape(err)}</li>"
        for idx, rec, err in invalid_preview
    )
    invalid_section = (
        f'<ul class="error-list">{invalid_items}</ul>'
        if invalid_items
        else '<p class="muted">No invalid records detected in input.</p>'
    )

    log_block = html.escape(action_log) if action_log else "Run an action above to see CLI output."

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Robust User Data Importer MVP</title>
  <style>
    :root {{
      --bg: #0f172a;
      --card: #1e293b;
      --border: #334155;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-hover: #0ea5e9;
      --ok: #22c55e;
      --err: #f87171;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 1rem;
    }}
    .container {{ max-width: 900px; margin: 0 auto; display: grid; gap: 1rem; }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.1rem 1.25rem;
    }}
    h1 {{ margin: 0 0 0.25rem; font-size: 1.4rem; }}
    h2 {{ margin: 0 0 0.75rem; font-size: 1.05rem; color: var(--accent); }}
    .muted {{ color: var(--muted); font-size: 0.92rem; margin: 0; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 0.65rem; margin-top: 0.9rem; }}
    button {{
      cursor: pointer;
      border: 0;
      border-radius: 8px;
      padding: 0.6rem 1rem;
      font-weight: 600;
      font-size: 0.92rem;
      background: var(--accent);
      color: #082f49;
    }}
    button:hover {{ background: var(--accent-hover); }}
    button.secondary {{ background: #334155; color: var(--text); }}
    button.secondary:hover {{ background: #475569; }}
    .banner {{
      padding: 0.7rem 0.95rem;
      border-radius: 8px;
      font-size: 0.92rem;
      border: 1px solid var(--border);
    }}
    .banner.ok {{ background: rgba(34, 197, 94, 0.14); border-color: var(--ok); }}
    .banner.err {{ background: rgba(248, 113, 113, 0.14); border-color: var(--err); }}
    .banner.info {{ background: rgba(56, 189, 248, 0.12); border-color: var(--accent); }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 0.75rem;
    }}
    .stat {{
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 0.75rem;
    }}
    .stat strong {{ display: block; font-size: 1.35rem; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; }}
    th, td {{
      text-align: left;
      padding: 0.55rem 0.5rem;
      border-bottom: 1px solid var(--border);
      word-break: break-word;
    }}
    th {{ color: var(--muted); font-weight: 600; }}
    pre, textarea {{
      width: 100%;
      background: #0b1120;
      color: #e2e8f0;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 0.8rem;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.85rem;
      overflow-x: auto;
      margin: 0;
    }}
    textarea {{ min-height: 120px; resize: vertical; }}
    .error-list {{ margin: 0; padding-left: 1.2rem; color: #fecaca; font-size: 0.9rem; }}
    .error-list li {{ margin-bottom: 0.35rem; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>Robust User Data Importer MVP</h1>
      <p class="muted">External preview of <code>user_data_importer_mvp</code> (<code>data/users.txt</code> &rarr; <code>output/imported_users.txt</code>)</p>
      <div class="actions">
        <form method="post" action="/import">
          <button type="submit">1. Import User Data</button>
        </form>
        <form method="post" action="/view">
          <button type="submit" class="secondary">2. View Imported Users</button>
        </form>
      </div>
    </div>

    {status_banner}

    <div class="stats">
      <div class="stat">
        <span class="muted">Valid Input Records</span>
        <strong>{len(valid_preview)}</strong>
      </div>
      <div class="stat">
        <span class="muted">Invalid Input Records</span>
        <strong>{len(invalid_preview)}</strong>
      </div>
      <div class="stat">
        <span class="muted">Saved Output Records</span>
        <strong>{len(imported_rows)}</strong>
      </div>
    </div>

    <div class="card">
      <h2>Imported Users (<code>output/imported_users.txt</code>)</h2>
      <table>
        <thead>
          <tr><th>ID</th><th>Name</th><th>Email</th></tr>
        </thead>
        <tbody>{imported_table_rows}</tbody>
      </table>
    </div>

    <div class="card">
      <h2>Validation Issues in Input</h2>
      {invalid_section}
    </div>

    <div class="card">
      <h2>Edit Input Records (<code>data/users.txt</code>)</h2>
      <form method="post" action="/save-input">
        <textarea name="records">{html.escape(raw_input)}</textarea>
        <div class="actions">
          <button type="submit" class="secondary">Save &amp; Run Import</button>
        </div>
      </form>
    </div>

    <div class="card">
      <h2>CLI Output Log</h2>
      <pre>{log_block}</pre>
    </div>
  </div>
</body>
</html>"""


class ImporterHandler(BaseHTTPRequestHandler):
    """Serve the user data importer preview and handle form actions."""

    def _send_html(self, body, status=HTTPStatus.OK):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self._send_html("<h1>404 Not Found</h1>", HTTPStatus.NOT_FOUND)
            return
        self._send_html(render_page())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length).decode("utf-8") if length > 0 else ""

        if self.path == "/import":
            log = capture_call(import_users, str(INPUT_FILE), str(OUTPUT_FILE))
            self._send_html(
                render_page(log, "Imported valid records from data/users.txt.", "ok")
            )
            return

        if self.path == "/view":
            log = capture_call(display_users, str(OUTPUT_FILE))
            self._send_html(
                render_page(log, "Loaded imported records from output/imported_users.txt.", "info")
            )
            return

        if self.path == "/save-input":
            params = parse_qs(raw_body, keep_blank_values=True)
            records = params.get("records", [""])[0].replace("\r\n", "\n")
            INPUT_FILE.write_text(records, encoding="utf-8")
            log = capture_call(import_users, str(INPUT_FILE), str(OUTPUT_FILE))
            self._send_html(
                render_page(log, "Saved data/users.txt and ran import.", "ok")
            )
            return

        self._send_html("<h1>404 Not Found</h1>", HTTPStatus.NOT_FOUND)

    def log_message(self, format, *args):
        """Suppress noisy per-request stderr logs unless needed."""
        return


def main():
    parser = argparse.ArgumentParser(description="Web preview for user_data_importer_mvp")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), ImporterHandler)
    print(f"Preview server listening on http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
