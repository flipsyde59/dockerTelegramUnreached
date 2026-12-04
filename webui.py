import os
import glob
import subprocess
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

CONFIG_DIR = "/configs"
ACTIVE_CONF = "/etc/amnezia/amneziawg/awg0.conf"
STATE_FILE = "/tmp/current_vpn.txt"


def get_configs():
    files = sorted(glob.glob(os.path.join(CONFIG_DIR, "*.conf")))
    return [os.path.basename(f) for f in files]


def get_current_config():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return f.read().strip()
    return os.environ.get("VPN_CONFIG", "Не выбран")


def get_external_ip():
    try:
        req = urllib.request.urlopen("https://ifconfig.me", timeout=4)
        return req.read().decode("utf-8").strip()
    except Exception:
        return "Ошибка / Нет сети"


def switch_vpn(filename):
    src = os.path.join(CONFIG_DIR, filename)
    if not os.path.isfile(src):
        return False, "Файл не найден"

    subprocess.run(["awg-quick", "down", "awg0"], stderr=subprocess.DEVNULL)

    os.makedirs(os.path.dirname(ACTIVE_CONF), exist_ok=True)
    with open(src, "r") as f_in, open(ACTIVE_CONF, "w") as f_out:
        for line in f_in:
            if not line.strip().startswith("DNS"):
                f_out.write(line)
    os.chmod(ACTIVE_CONF, 0o600)

    with open("/etc/resolv.conf", "w") as f:
        f.write("nameserver 1.1.1.1\n")

    res = subprocess.run(["awg-quick", "up", "awg0"], capture_output=True, text=True)
    if res.returncode != 0:
        return False, res.stderr

    with open(STATE_FILE, "w") as f:
        f.write(filename)
    return True, "OK"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        configs = get_configs()
        current = get_current_config()
        ip = get_external_ip()

        buttons = ""
        for cfg in configs:
            active_cls = "active" if cfg == current else ""
            badge = " (Активен)" if cfg == current else ""
            buttons += f'''
            <form method="POST" action="/switch">
                <input type="hidden" name="config" value="{cfg}">
                <button type="submit" class="btn {active_cls}">{cfg}{badge}</button>
            </form>'''

        html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AmneziaWG Switcher</title>
    <style>
        body {{ font-family: system-ui, sans-serif; background: #121212; color: #eee; max-width: 480px; margin: 40px auto; padding: 20px; }}
        .card {{ background: #1e1e1e; padding: 20px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.4); }}
        .status {{ background: #262626; padding: 12px; border-radius: 8px; margin-bottom: 20px; line-height: 1.6; }}
        .ip {{ color: #4ade80; font-weight: bold; font-family: monospace; font-size: 1.1em; }}
        .btn {{ width: 100%; padding: 12px; margin: 6px 0; border: 1px solid #333; border-radius: 8px; background: #2a2a2a; color: #fff; font-size: 15px; cursor: pointer; text-align: left; transition: 0.2s; }}
        .btn:hover {{ background: #383838; }}
        .btn.active {{ border-color: #4ade80; background: #1b3324; font-weight: bold; }}
        .tg-link {{ display: block; text-align: center; margin-top: 20px; color: #60a5fa; text-decoration: none; }}
    </style>
</head>
<body>
    <div class="card">
        <h2>AmneziaWG Управление</h2>
        <div class="status">
            <div>Текущий конфиг: <b>{current}</b></div>
            <div>Внешний IP: <span class="ip">{ip}</span></div>
        </div>
        <div>Выберите сервер:</div>
        {buttons or "<p>Нет .conf файлов в папке configs/</p>"}
        <a href="http://localhost:3000" target="_blank" class="tg-link">Открыть Telegram (порт 3000) &rarr;</a>
    </div>
</body>
</html>"""
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def do_POST(self):
        if self.path == "/switch":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            params = parse_qs(body)
            cfg = params.get("config", [""])[0]
            if cfg:
                switch_vpn(cfg)
            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
