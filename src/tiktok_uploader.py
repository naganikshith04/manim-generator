"""
TikTok video uploader — Content Posting API v2 (FILE_UPLOAD / DIRECT_POST).

Setup:
  1. Register a TikTok developer app at https://developers.tiktok.com
  2. Enable products: Login Kit + Content Posting API
  3. Request scopes: video.upload, video.publish
  4. Complete OAuth2 flow once via tiktok_auth.py helper → saves tokens
  5. Set TIKTOK_ACCESS_TOKEN (and TIKTOK_REFRESH_TOKEN) in .env
     OR let tiktok_auth.py write them to data/tiktok_token.json

Token lifecycle:
  - Access tokens expire in 24h (sandbox) / 365 days (production)
  - Refresh token valid 365 days
  - Run tiktok_auth.py --refresh to get a new access token before expiry

Video requirements (already met by our pipeline):
  - Container: MP4
  - Codec:  H.264 (video) + AAC (audio)
  - Aspect: 9:16 recommended (1080x1920)
  - FPS:    24–60
  - Duration: 3–60s for best discovery (up to 10min supported)
  - Size:   ≤ 4 GB, each chunk ≤ 64 MB
"""
import os
import sys
import time
import json
import math
from pathlib import Path
from typing import Optional

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import settings

TOKEN_FILE = Path(__file__).parent.parent / "data" / "tiktok_token.json"

CHUNK_SIZE = 10 * 1024 * 1024  # 10 MB per chunk (well within 64 MB limit)


class TikTokUploader:
    API_BASE = "https://open.tiktokapis.com/v2"

    def __init__(self):
        self.access_token = self._load_token()
        if not self.access_token:
            raise ValueError(
                "TikTok access token not found.\n"
                "Run:  python tiktok_auth.py   to complete OAuth flow.\n"
                "Or set TIKTOK_ACCESS_TOKEN in .env"
            )

    # ── Token management ──────────────────────────────────────────────────
    def _load_token(self) -> str:
        """Load token from env or tiktok_token.json."""
        # 1. Env var wins
        env_token = os.getenv("TIKTOK_ACCESS_TOKEN", "")
        if env_token:
            return env_token
        # 2. Token file
        if TOKEN_FILE.exists():
            try:
                data = json.loads(TOKEN_FILE.read_text())
                return data.get("access_token", "")
            except Exception:
                pass
        return ""

    # ── Upload ────────────────────────────────────────────────────────────
    def upload_video(
        self,
        video_path: Path,
        caption: str,
        privacy: str = "PUBLIC_TO_EVERYONE",
    ) -> Optional[str]:
        """
        Upload a video to TikTok via DIRECT_POST (FILE_UPLOAD).

        Args:
            video_path: Local MP4 file.
            caption:    Caption + hashtags (max 2200 chars).
            privacy:    PUBLIC_TO_EVERYONE | MUTUAL_FOLLOW_FRIENDS | SELF_ONLY

        Returns:
            publish_id on success, None on failure.
        """
        video_path = Path(video_path)
        if not video_path.exists():
            print(f"[TT] ❌ Video not found: {video_path}")
            return None

        file_size    = video_path.stat().st_size
        total_chunks = max(1, math.ceil(file_size / CHUNK_SIZE))
        print(f"[TT] Uploading: {video_path.name} ({file_size // 1024} KB, {total_chunks} chunk(s))")

        # ── Step 1: Init upload ───────────────────────────────────────────
        print("[TT] Step 1/3: Initializing upload...")
        init_resp = requests.post(
            f"{self.API_BASE}/post/publish/video/init/",
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type":  "application/json; charset=UTF-8",
            },
            json={
                "post_info": {
                    "title":                    caption[:2200],
                    "privacy_level":            privacy,
                    "disable_duet":             False,
                    "disable_comment":          False,
                    "disable_stitch":           False,
                    "video_cover_timestamp_ms": 1000,
                },
                "source_info": {
                    "source":             "FILE_UPLOAD",
                    "video_size":         file_size,
                    "chunk_size":         CHUNK_SIZE,
                    "total_chunk_count":  total_chunks,
                },
            },
            timeout=30,
        )

        if init_resp.status_code != 200:
            print(f"[TT] ❌ Init failed ({init_resp.status_code}): {init_resp.text}")
            return None

        init_data  = init_resp.json().get("data", {})
        publish_id = init_data.get("publish_id")
        upload_url = init_data.get("upload_url")

        if not publish_id or not upload_url:
            print(f"[TT] ❌ Missing publish_id/upload_url: {init_resp.json()}")
            return None

        print(f"[TT] publish_id: {publish_id}")

        # ── Step 2: Upload chunks ─────────────────────────────────────────
        print(f"[TT] Step 2/3: Uploading {total_chunks} chunk(s)...")
        with open(video_path, "rb") as f:
            for chunk_idx in range(total_chunks):
                chunk_data  = f.read(CHUNK_SIZE)
                actual_size = len(chunk_data)
                start       = chunk_idx * CHUNK_SIZE
                end         = start + actual_size - 1

                chunk_resp = requests.put(
                    upload_url,
                    headers={
                        "Content-Range": f"bytes {start}-{end}/{file_size}",
                        "Content-Type":  "video/mp4",
                    },
                    data=chunk_data,
                    timeout=120,
                )
                if chunk_resp.status_code not in (200, 201, 206):
                    print(f"[TT] ❌ Chunk {chunk_idx+1} failed: {chunk_resp.status_code} {chunk_resp.text[:200]}")
                    return None
                print(f"[TT]   Chunk {chunk_idx+1}/{total_chunks} ✅")

        # ── Step 3: Poll publish status ───────────────────────────────────
        print("[TT] Step 3/3: Waiting for TikTok to process & publish...")
        for attempt in range(24):   # up to 120s
            time.sleep(5)
            status_resp = requests.post(
                f"{self.API_BASE}/post/publish/status/fetch/",
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type":  "application/json; charset=UTF-8",
                },
                json={"publish_id": publish_id},
                timeout=15,
            )
            if status_resp.status_code != 200:
                print(f"[TT] Status check error: {status_resp.status_code}")
                continue

            status_data = status_resp.json().get("data", {})
            status      = status_data.get("status", "UNKNOWN")
            print(f"[TT]   [{attempt+1}] status: {status}")

            if status == "PUBLISH_COMPLETE":
                post_ids = status_data.get("publicaly_available_post_id", [])
                share_id = post_ids[0] if post_ids else None
                print(f"[TT] ✅ Published! publish_id: {publish_id}")
                if share_id:
                    print(f"[TT]    Share ID: {share_id}")
                return publish_id
            elif status in ("FAILED", "CANCELLED"):
                fail_reason = status_data.get("fail_reason", "unknown")
                print(f"[TT] ❌ Publish failed: {fail_reason}")
                return None
            # PROCESSING_UPLOAD / PROCESSING_DOWNLOAD / SENDING_TO_USER_INBOX → keep waiting

        print("[TT] ❌ Timed out waiting for publish")
        return None


# ── CLI test ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test TikTok video upload")
    parser.add_argument("video", help="Path to video file")
    parser.add_argument("--caption", default="Can you solve this? 🧠 #learnontiktok #math #fyp")
    parser.add_argument("--privacy", default="SELF_ONLY", help="PUBLIC_TO_EVERYONE | SELF_ONLY (default: SELF_ONLY for testing)")
    args = parser.parse_args()

    uploader = TikTokUploader()
    pub_id = uploader.upload_video(Path(args.video), args.caption, privacy=args.privacy)

    if pub_id:
        print(f"\n✅ Success! publish_id: {pub_id}")
    else:
        print("\n❌ Upload failed")
        sys.exit(1)
