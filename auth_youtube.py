"""
YouTube OAuth re-auth with Analytics scope — works from any machine.

How it works:
1. Script prints a Google auth URL
2. You open it in any browser and click Allow
3. Browser redirects to localhost and shows "Connection Refused" — that's fine
4. Copy the FULL URL from the address bar and paste it here
5. Done.
"""
import pickle
import re
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]

CLIENT_SECRETS = Path(__file__).parent / "client_secrets.json"
TOKEN_FILE     = Path(__file__).parent / "token.pickle"

flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRETS), SCOPES)
flow.redirect_uri = "http://localhost:1"

auth_url, _ = flow.authorization_url(access_type="offline", prompt="consent")

print("\n" + "="*60)
print("STEP 1: Open this URL in your browser:")
print("="*60)
print(f"\n{auth_url}\n")
print("="*60)
print("STEP 2: Click Allow / sign in with naganikshith02@gmail.com")
print()
print("STEP 3: Browser will redirect to localhost and show")
print("        'This site can't be reached' — that's expected.")
print()
print("STEP 4: Copy the FULL URL from the address bar and paste below.")
print("        It will look like: http://localhost:1/?code=4/0AX...&scope=...")
print("="*60)

redirected_url = input("\nPaste the full URL here: ").strip()

# Extract code from the URL
parsed = urlparse(redirected_url)
params = parse_qs(parsed.query)

if "code" not in params:
    print(f"\n❌ Could not find 'code' in URL. Got params: {list(params.keys())}")
    print("Make sure you copied the full URL from the address bar.")
    exit(1)

code = params["code"][0]
print(f"\n✅ Got authorization code.")

flow.fetch_token(code=code)
creds = flow.credentials

with open(TOKEN_FILE, "wb") as f:
    pickle.dump(creds, f)

print(f"✅ Token saved to {TOKEN_FILE}")
print(f"   Scopes granted: {list(creds.scopes)}")
print("\nDone! Analytics API now accessible.")
