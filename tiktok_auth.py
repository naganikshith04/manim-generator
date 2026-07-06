"""
TikTok OAuth2 helper — run this ONCE to get access + refresh tokens.

Usage:
    python tiktok_auth.py           # Full OAuth flow
    python tiktok_auth.py --refresh # Refresh access token using saved refresh token

Tokens are saved to data/tiktok_token.json and can also be exported to .env.

Steps:
  1. Create app at https://developers.tiktok.com
  2. Set TIKTOK_CLIENT_KEY and TIKTOK_CLIENT_SECRET in .env
  3. Add redirect URI: http://localhost:8080/callback
  4. Run this script → it opens browser for auth → saves tokens
"""
import os
import sys
import json
import time
import base64
import hashlib
import secrets
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, urlparse, parse_qs
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN_FILE    = Path("data/tiktok_token.json")
REDIRECT_URI  = os.environ.get("TIKTOK_REDIRECT_URI", "http://localhost:8080/callback")
AUTH_BASE     = "https://www.tiktok.com/v2/auth/authorize/"
TOKEN_URL     = "https://open.tiktokapis.com/v2/oauth/token/"
SCOPES        = "video.upload,video.publish,user.info.basic"


# ── PKCE helpers ──────────────────────────────────────────────────────────
def _generate_pkce():
    verifier  = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).rstrip(b"=").decode()
    return verifier, challenge


# ── Local callback server ──────────────────────────────────────────────────
_auth_code = None

class _CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global _auth_code
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        code   = params.get("code", [None])[0]
        if code:
            _auth_code = code
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"<h2>Auth complete! You can close this tab.</h2>")
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"<h2>Auth failed - no code received.</h2>")

    def log_message(self, *args):
        pass  # suppress server logs


# ── Full OAuth flow ───────────────────────────────────────────────────────
def do_auth_flow():
    client_key    = os.getenv("TIKTOK_CLIENT_KEY", "")
    client_secret = os.getenv("TIKTOK_CLIENT_SECRET", "")
    if not client_key or not client_secret:
        sys.exit("Set TIKTOK_CLIENT_KEY and TIKTOK_CLIENT_SECRET in .env first.")

    verifier, challenge = _generate_pkce()
    state = secrets.token_urlsafe(16)

    auth_url = AUTH_BASE + "?" + urlencode({
        "client_key":             client_key,
        "scope":                  SCOPES,
        "response_type":          "code",
        "redirect_uri":           REDIRECT_URI,
        "state":                  state,
        "code_challenge":         challenge,
        "code_challenge_method":  "S256",
    })

    print(f"\nOpen this URL in your browser to authorize TikTok:")
    print(f"\n{auth_url}\n")

    if os.environ.get("TIKTOK_MANUAL"):
        # Manual mode: user pastes the redirect URL after approving
        print("After approving, your browser will redirect to a URL starting with:")
        print(f"  {REDIRECT_URI}?code=...")
        print("\nCopy that full URL from your browser address bar and paste it here:")
        callback_url = input("Paste redirect URL: ").strip()
        parsed_cb = urlparse(callback_url)
        params_cb  = parse_qs(parsed_cb.query)
        _auth_code = params_cb.get("code", [None])[0]
        if not _auth_code:
            sys.exit("No code found in URL.")
    else:
        # Server mode: local callback server
        server = HTTPServer(("0.0.0.0", 8080), _CallbackHandler)
        server.timeout = 120
        print("Waiting for callback on 0.0.0.0:8080 (120s timeout)...")
        server.handle_request()
        if not _auth_code:
            sys.exit("No auth code received.")

    # Exchange code for tokens
    print("\nExchanging code for tokens...")
    resp = requests.post(
        TOKEN_URL,
        data={
            "client_key":     client_key,
            "client_secret":  client_secret,
            "code":           _auth_code,
            "grant_type":     "authorization_code",
            "redirect_uri":   REDIRECT_URI,
            "code_verifier":  verifier,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    data = resp.json()

    if "error" in data:
        sys.exit(f"Token exchange failed: {data}")

    _save_tokens(data)


# ── Refresh ───────────────────────────────────────────────────────────────
def do_refresh():
    client_key    = os.getenv("TIKTOK_CLIENT_KEY", "")
    client_secret = os.getenv("TIKTOK_CLIENT_SECRET", "")
    if not TOKEN_FILE.exists():
        sys.exit("No token file found. Run full auth flow first.")

    saved = json.loads(TOKEN_FILE.read_text())
    refresh_token = saved.get("refresh_token") or os.getenv("TIKTOK_REFRESH_TOKEN", "")
    if not refresh_token:
        sys.exit("No refresh_token available. Run full auth flow first.")

    print("Refreshing access token...")
    resp = requests.post(
        TOKEN_URL,
        data={
            "client_key":     client_key,
            "client_secret":  client_secret,
            "grant_type":     "refresh_token",
            "refresh_token":  refresh_token,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    data = resp.json()

    if "error" in data:
        sys.exit(f"Token refresh failed: {data}")

    _save_tokens(data)


# ── Save ──────────────────────────────────────────────────────────────────
def _save_tokens(data: dict):
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    # Merge with existing (preserve refresh_token if new response omits it)
    existing = {}
    if TOKEN_FILE.exists():
        try:
            existing = json.loads(TOKEN_FILE.read_text())
        except Exception:
            pass

    merged = {**existing, **data, "saved_at": int(time.time())}
    TOKEN_FILE.write_text(json.dumps(merged, indent=2))

    access_token  = data.get("access_token", "")
    expires_in    = data.get("expires_in", "?")
    refresh_token = data.get("refresh_token", existing.get("refresh_token", ""))

    print(f"\n✅ Tokens saved to {TOKEN_FILE}")
    print(f"   access_token  (first 20): {access_token[:20]}...")
    print(f"   expires_in:               {expires_in}s")
    print(f"   refresh_token (first 20): {refresh_token[:20]}..." if refresh_token else "   refresh_token: (not returned)")
    print(f"\nAdd to .env:")
    print(f"  TIKTOK_ACCESS_TOKEN={access_token}")
    if refresh_token:
        print(f"  TIKTOK_REFRESH_TOKEN={refresh_token}")


# ── Main ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="TikTok OAuth2 helper")
    parser.add_argument("--refresh", action="store_true", help="Refresh existing token")
    parser.add_argument("--manual",  action="store_true", help="Manually paste redirect URL instead of callback server")
    args = parser.parse_args()

    if args.manual:
        os.environ["TIKTOK_MANUAL"] = "1"

    if args.refresh:
        do_refresh()
    else:
        do_auth_flow()
