"""
YouTube OAuth helper — run once per channel to generate token_{channel}.pickle

Usage:
    python auth_channel.py math    # generates token_math.pickle
    python auth_channel.py cs      # generates token_cs.pickle
    python auth_channel.py ai      # generates token_ai.pickle

Prerequisites:
    1. Go to https://console.cloud.google.com/
    2. Create (or select) a project for each channel
    3. Enable YouTube Data API v3
    4. Create OAuth 2.0 Desktop credentials
    5. Download and save as client_secrets_{channel}.json in project root

This opens a browser for Google sign-in to the correct YouTube account.
"""
import sys
import pickle
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]

VALID_CHANNELS = ["math", "cs", "ai"]

def auth(channel_name: str):
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        print("Install dependencies: pip install google-api-python-client google-auth-oauthlib")
        sys.exit(1)

    root = Path(__file__).parent
    secrets = root / f"client_secrets_{channel_name}.json"
    token_out = root / f"token_{channel_name}.pickle"

    if not secrets.exists():
        print(f"\n❌ Missing: {secrets}")
        print(f"\nSteps to fix:")
        print(f"  1. Go to https://console.cloud.google.com/")
        print(f"  2. Create a project for the '{channel_name}' channel")
        print(f"  3. Enable 'YouTube Data API v3'")
        print(f"  4. APIs & Services → Credentials → Create OAuth 2.0 Client ID (Desktop app)")
        print(f"  5. Download JSON → save as: {secrets.name}")
        sys.exit(1)

    print(f"\n🔐 Authenticating YouTube channel: {channel_name}")
    print(f"   Secrets: {secrets.name}")
    print(f"   Token output: {token_out.name}")
    PORT = 9876
    print(f"\n{'='*60}")
    print(f"SSH PORT FORWARD REQUIRED — run this in a NEW terminal on your local PC:")
    print(f"")
    print(f"  ssh -L {PORT}:localhost:{PORT} nagan@100.96.2.111")
    print(f"")
    print(f"Then come back here and press Enter to continue...")
    print(f"{'='*60}")
    input()

    flow = InstalledAppFlow.from_client_secrets_file(str(secrets), SCOPES)
    creds = flow.run_local_server(
        port=PORT,
        open_browser=False,
        success_message="Auth complete! You can close this tab.",
    )

    with open(token_out, "wb") as f:
        pickle.dump(creds, f)

    # Quick verify
    yt = build("youtube", "v3", credentials=creds)
    resp = yt.channels().list(part="snippet", mine=True).execute()
    items = resp.get("items", [])
    if items:
        ch_title = items[0]["snippet"]["title"]
        ch_id = items[0]["id"]
        print(f"\n✅ Authenticated as: {ch_title} (ID: {ch_id})")
        print(f"   Token saved: {token_out}")
    else:
        print(f"\n⚠️  Auth succeeded but no channel found — check you signed into the right account.")
        print(f"   Token saved: {token_out}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in VALID_CHANNELS:
        print(f"Usage: python auth_channel.py [{' | '.join(VALID_CHANNELS)}]")
        sys.exit(1)
    auth(sys.argv[1])
