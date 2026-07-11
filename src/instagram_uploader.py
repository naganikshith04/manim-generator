"""
Instagram Reels uploader — Meta Graph API v21.0 (resumable upload).

Setup:
  1. Create a Meta Developer app at https://developers.facebook.com
  2. Add product: Instagram Graph API
  3. Grant: instagram_basic, instagram_content_publish, pages_read_engagement
  4. Get a Long-Lived User Access Token (valid 60 days; refresh before expiry)
  5. Set INSTAGRAM_ACCESS_TOKEN and INSTAGRAM_USER_ID in .env

Token refresh:
  curl "https://graph.facebook.com/v21.0/oauth/access_token
        ?grant_type=fb_exchange_token
        &client_id={APP_ID}
        &client_secret={APP_SECRET}
        &fb_exchange_token={CURRENT_TOKEN}"

Video requirements (already met by our pipeline):
  - Container: MP4
  - Codec:  H.264 (video) + AAC (audio)
  - Aspect: 9:16 (1080x1920)
  - FPS:    24–60
  - Duration: 3–90s
  - Size:   ≤ 1 GB
"""
import os
import sys
import time
import json
from pathlib import Path
from typing import Optional

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings


class InstagramUploader:
    API_BASE    = "https://graph.facebook.com/v21.0"
    UPLOAD_BASE = "https://rupload.facebook.com"

    def __init__(self, channel_name: str = "math"):
        """
        Multi-account support via channel_name: "math" | "cs" | "ai"

        Env vars (set in .env):
          INSTAGRAM_ACCESS_TOKEN_MATH  + INSTAGRAM_USER_ID_MATH
          INSTAGRAM_ACCESS_TOKEN_CS    + INSTAGRAM_USER_ID_CS
          INSTAGRAM_ACCESS_TOKEN_AI    + INSTAGRAM_USER_ID_AI

        Falls back to legacy INSTAGRAM_ACCESS_TOKEN / INSTAGRAM_USER_ID
        when channel-specific vars are absent.
        """
        self.channel_name = channel_name.upper()
        suffix = f"_{self.channel_name}"

        # Try channel-specific env vars first, fall back to legacy
        self.access_token = (
            os.getenv(f"INSTAGRAM_ACCESS_TOKEN{suffix}", "")
            or os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
        )
        self.user_id = (
            os.getenv(f"INSTAGRAM_USER_ID{suffix}", "")
            or os.getenv("INSTAGRAM_USER_ID", "")
        )

        if not self.access_token or not self.user_id:
            raise ValueError(
                f"Instagram credentials not found for channel '{channel_name}'.\n"
                f"Set INSTAGRAM_ACCESS_TOKEN_{self.channel_name} and "
                f"INSTAGRAM_USER_ID_{self.channel_name} in .env\n"
                "See module docstring for setup instructions."
            )

    # ──────────────────────────────────────────────────────────────────────
    def upload_reel(self, video_path: Path, caption: str, retries: int = 2) -> Optional[str]:
        """
        Upload a Reel to Instagram.  Retries up to `retries` times on failure
        (PROCESSING_FAILED is often transient — a fresh container fixes it).

        Returns:
            media_id string on success, None on all attempts exhausted.
        """
        for attempt in range(1, retries + 1):
            result = self._upload_reel_once(video_path, caption)
            if result:
                return result
            if attempt < retries:
                print(f"[IG] Retry {attempt}/{retries - 1} after 30s...")
                time.sleep(30)
        return None

    def _upload_reel_once(self, video_path: Path, caption: str) -> Optional[str]:
        """
        Single upload attempt — called by upload_reel.

        Returns:
            media_id string on success, None on failure.
        """
        video_path = Path(video_path)
        if not video_path.exists():
            print(f"[IG] ❌ Video not found: {video_path}")
            return None

        file_size = video_path.stat().st_size
        print(f"[IG] Uploading Reel: {video_path.name} ({file_size // 1024} KB)")

        # ── Step 1: Create resumable container ────────────────────────────
        print("[IG] Step 1/4: Creating upload container...")
        resp = requests.post(
            f"{self.API_BASE}/{self.user_id}/media",
            params={
                "media_type":   "REELS",
                "upload_type":  "resumable",
                "caption":      caption[:2200],
                "share_to_feed": "true",
                "access_token": self.access_token,
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        container_id = data.get("id")
        upload_uri   = data.get("uri")

        if not container_id or not upload_uri:
            print(f"[IG] ❌ Container creation failed: {data}")
            return None

        print(f"[IG] Container ID: {container_id}")

        # ── Step 2: Upload binary data (streamed — never loads full file into RAM) ──
        print("[IG] Step 2/4: Uploading video bytes (streaming)...")

        for attempt in range(3):
            with open(video_path, "rb") as f:
                upload_resp = requests.post(
                    upload_uri,
                    headers={
                        "Authorization":    f"Bearer {self.access_token}",
                        "Content-Type":     "application/octet-stream",
                        "Content-Length":   str(file_size),
                        "Offset":           "0",
                        "X-Entity-Length":  str(file_size),
                        "X-Entity-Type":    "video/mp4",
                        "X-Entity-Name":    video_path.name,
                    },
                    data=f,          # stream from disk — no full-file read into RAM
                    timeout=300,
                )
            if upload_resp.status_code == 200:
                print(f"[IG] Upload complete (HTTP {upload_resp.status_code})")
                break
            print(f"[IG] Upload attempt {attempt+1}/3 failed ({upload_resp.status_code}): {upload_resp.text[:200]}")
            if attempt < 2:
                time.sleep(15 * (attempt + 1))
        else:
            upload_resp.raise_for_status()

        # ── Step 3: Poll container status ──────────────────────────────────
        print("[IG] Step 3/4: Waiting for processing...")
        for attempt in range(30):   # up to 150s (Meta can be slow)
            time.sleep(5)
            status_resp = requests.get(
                f"{self.API_BASE}/{container_id}",
                params={"fields": "status_code,error_message,error_type", "access_token": self.access_token},
                timeout=15,
            )
            resp_json = status_resp.json()
            status_code = resp_json.get("status_code", "UNKNOWN")
            error_msg   = resp_json.get("error_message", "")
            error_type  = resp_json.get("error_type", "")
            print(f"[IG]   [{attempt+1}] status: {status_code}" + (f" | {error_type}: {error_msg}" if error_msg else ""))

            if status_code == "FINISHED":
                break
            elif status_code in ("ERROR", "EXPIRED", "PROCESSING_FAILED"):
                print(f"[IG] ❌ Container failed: {status_code} — {error_type}: {error_msg}")
                return None
            # IN_PROGRESS / PUBLISHED / UNKNOWN → keep polling
        else:
            print("[IG] ❌ Timed out waiting for container processing (150s)")
            return None

        # ── Step 4: Publish ────────────────────────────────────────────────
        print("[IG] Step 4/4: Publishing...")
        pub_resp = requests.post(
            f"{self.API_BASE}/{self.user_id}/media_publish",
            params={
                "creation_id":  container_id,
                "access_token": self.access_token,
            },
            timeout=30,
        )
        pub_resp.raise_for_status()
        media_id = pub_resp.json().get("id")
        print(f"[IG] ✅ Published! Media ID: {media_id}")
        print(f"[IG]    URL: https://www.instagram.com/reel/{media_id}/")
        return media_id

    # ──────────────────────────────────────────────────────────────────────
    def check_token_expiry(self) -> dict:
        """
        Returns token debug info (expiry, scopes).
        Useful for checking when you need to refresh.
        """
        resp = requests.get(
            f"{self.API_BASE}/debug_token",
            params={
                "input_token":  self.access_token,
                "access_token": self.access_token,
            },
            timeout=15,
        )
        return resp.json().get("data", {})


# ── CLI test ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test Instagram Reel upload")
    parser.add_argument("video", help="Path to video file")
    parser.add_argument("--caption", default="Test Reel from pipeline 🧠 #MathShorts #Reels")
    parser.add_argument("--check-token", action="store_true", help="Check token info only")
    args = parser.parse_args()

    uploader = InstagramUploader()

    if args.check_token:
        info = uploader.check_token_expiry()
        print(json.dumps(info, indent=2))
    else:
        media_id = uploader.upload_reel(Path(args.video), args.caption)
        if media_id:
            print(f"\n✅ Success! Media ID: {media_id}")
        else:
            print("\n❌ Upload failed")
            sys.exit(1)
