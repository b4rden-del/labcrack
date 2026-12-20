#!/usr/bin/env python3
import hashlib
import base64
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs

# Reversed partial hash segments to prevent direct guessing via nano/cat
_REV_PRE = "   56ff7054ce47092d7590763f7d6348608e29e11afbc2919ff7bc514d48   "
_REV_SUF = "   1444bb   "

# Encrypted vault blob (100% English content inside) unlocked only with valid credentials
_VAULT_BLOB = (
    "FPG860rmdP9vhvahvDhNxDavej7JvMeUyT5s1Kir/3KwI49hxxidxiIpvS9F6QdgR5HC26kZjauN"
    "aRrWY04Cc9m6pfZgKvTBYG8y1ElLoUlPwnNkEtilQV70dQ7G9QYpLOLdk1neeMIiwC72CLoa7axG"
    "pDvksW4PXE3I1sjv3CGMcqiP5rLQhM3HzJWApQesRGe8GYQ1pPuzQ/ex5pX86RBroEO/vYxe5Fpi"
    "ULmm58Jy3x76hdSHmBtvBtxCZkTUxWQXZff5GWvLVfF9SitCySUkulROmgFSky/q+OTIhJHTipFs"
    "D5V1SPLQET+RzVU41y5UI9AFNQtge6uyp6xry32Q2T4t2o7h2PaI2uj66cIrtsDJjcywnB1LQrNS"
    "u+7Bgkd6D85HOc/K8UQhbBv7pNhbnHO0HdTWyeQX+JQzrNs/x42fxx/v5K+jWSCh+8lQHvngt42n"
    "eabNPsswZlAy0Zn5BAAj1RW4SQzlIwGcfcOuhIfL9qXtiFof/KO3yybCrovPs39pwQcTLrruTVaX"
    "wHYD1faIPCcbzK+jlAYONcka+fikBbncYWnyrpj99LzSxaMP/hRiZgaD9EFTRdW2LIqLsQjKHn4V"
    "iQD11Rf8nJ/XJ3YnDkvxmpljV0CfXzG5VQmgTUAlU+AJooHvvDanuhXGhRRbRvDBw9QUlmfdgUlu"
    "vtCsD/G75A/nR04HoG3hOit2xQuabtuOlv/LUQU5Q72XSD+/akgC9CRabPIlt9wJRBKckz8bWYZf"
    "bb1fuV09golull0sIerGAkKh9MINmdOknAf6rjZOyyHODUfrUoaR7Kc7m9GoyKEeQgIZFWxNQC4Z"
    "tQc4efXaX54r+E5GlTVk37TrBkyqLHQHICbxm2uoTBJMuwLRnL/Q4HLIMEXOnW0puFLfkm5CiETv"
    "5rcAQ8MpHfK3Rmvxe7i5V0lJbvM3MZO1+Bz7UeUeb+xjthq+dFIQkv/w30TA2JKAK0SNtVZlSwif"
    "z85zkwQGiXxyvxxSjTSA+hwwvt7PzTwPBpE0H0PpHODgnv70ZmM+Y1dMjdB9MDY1N3TvquFcZJ3T"
    "qLKCUQaoeE9lCqGj9wMkH4og200ZLLEpK48j+WWnWUgqWQWj0Y+bw+08G5hEOH3KpJHDriobyy+f"
    "TVJWvrYQwEFggfsVxD2h4YUNp/g1OzovYXh3IBiuLdilx3XvuqErQjtes9H/5f7I5bzNWe4lmhFD"
    "Gfev6waIhezjpxJbTPeUsyL3u6ntcvhDRBpb8AFltBijylT7gNGJz2HIdVwlHnxkByBKctTDqVL7"
    "Z3XrbmJjr50fqlDzvF7h2itLU+FEdWSJRN1Iuq6WQyKFFYNacHUCpVjbzqy+6H0tatoilXx1mVfS"
    "FrdIYNJYapKU3VvvaWLQtCr3FcbIczxWFVAyNZjuVJDc6il+ThKGAQA6zT4rQnplSyCHMlfBFKEH"
    "CG3A9BvQzcYHZTUNlC6zTbYKr48gAx/2q3ep1OWZZiJReRGTDe970BibWq0/r6mkx943mBZTf4wQ"
    "WBZDCkFfnbu0oRzlyNViEWcjHzAylcexgCAuX/7won6GP1xmhnVBm0y18EOPT4aryPCS10vO3fOi"
    "84GNlilKhPlj5A=="
)

def _unlock_vault(user, pw):
    try:
        expected_hash = _REV_PRE.strip()[::-1] + _REV_SUF.strip()[::-1]
        combo = f"{user}:{pw}".encode("utf-8")
        
        if hashlib.sha256(combo).hexdigest() != expected_hash:
            return None
        
        raw_cipher = base64.b64decode(_VAULT_BLOB)
        plain = bytearray()
        for i, b in enumerate(raw_cipher):
            block_key = hashlib.sha256(combo + str(i // 32).encode("utf-8")).digest()
            plain.append(b ^ block_key[i % 32])
            
        return plain.decode("utf-8", errors="ignore")
    except Exception:
        return None

PORTAL_HTML = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Vulnerable Login Portal</title>
</head>
<body style="font-family: monospace; background: #111; color: #0f0; text-align: center; padding-top: 90px;">
    <h1>[ VULNERABLE LOGIN PORTAL ]</h1>
    <p style="color: #888; margin-bottom: 25px;">Authorized Lab Access Only</p>
    <form method="POST">
        <div style="margin-bottom: 12px;">
            <input type="text" name="username" placeholder="Username" required style="padding: 10px; width: 240px;">
        </div>
        <div style="margin-bottom: 15px;">
            <input type="password" name="password" placeholder="Password" required style="padding: 10px; width: 240px;">
        </div>
        <button type="submit" style="padding: 10px 30px; cursor: pointer; font-weight: bold;">LOGIN</button>
    </form>
</body>
</html>"""

class LabHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(PORTAL_HTML.encode("utf-8"))
        except Exception:
            pass

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = parse_qs(self.rfile.read(length).decode("utf-8", errors="ignore"))
            username = data.get("username", [""])[0]
            password = data.get("password", [""])[0]

            result_page = _unlock_vault(username, password)

            if result_page:
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(result_page.encode("utf-8"))
            else:
                self.send_response(403)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(b"<h1 style='color:red; text-align:center; margin-top:100px; font-family:monospace;'>ACCESS DENIED</h1>")
        except Exception:
            try:
                self.send_response(400)
                self.end_headers()
            except Exception:
                pass

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    HOST, PORT = "127.0.0.1", 8080
    server = None
    try:
        server = HTTPServer((HOST, PORT), LabHandler)
        print("=" * 58)
        print(f"[+] Server Started! Open http://{HOST}:{PORT} in your browser.")
        print("[i] Notice: This practice lab tool was created with AI.")
        print("[*] Press Ctrl+C to stop the server.")
        print("=" * 58)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Interrupted by user. Shutting down server...")
    except OSError as err:
        print(f"\n[-] Network/Port Error: {err} (Port {PORT} might already be in use)")
    except Exception as err:
        print(f"\n[-] Unexpected Error: {err}")
    finally:
        if server:
            server.server_close()
        sys.exit(0)

