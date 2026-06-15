"""
Run this on Windows to re-authenticate YouTube API.
Double-click or: python reauth_youtube.py
It will open a browser, ask you to log in, then save a fresh token.pickle.
"""
import pickle
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/youtube.force-ssl']
CLIENT_SECRETS = 'client_secrets.json'
TOKEN_FILE = 'token.pickle'

def main():
    print("Opening browser for YouTube authentication...")
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS, SCOPES)
    creds = flow.run_local_server(port=0)

    with open(TOKEN_FILE, 'wb') as f:
        pickle.dump(creds, f)
    print(f"\n✅ Token saved to {TOKEN_FILE}")

    # Quick test — list channel
    youtube = build('youtube', 'v3', credentials=creds)
    resp = youtube.channels().list(part='snippet', mine=True).execute()
    channel_name = resp['items'][0]['snippet']['title']
    print(f"✅ Authenticated as: {channel_name}")
    print("\nYou can close this window.")
    input("Press Enter to exit...")

if __name__ == '__main__':
    main()
