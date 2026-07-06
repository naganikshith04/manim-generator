"""
YouTube upload module using YouTube Data API v3
"""
import os
from pathlib import Path
from typing import Optional, Dict
import sys
import io
# Force UTF-8 on Windows stdout/stderr to avoid charmap encoding errors with emoji
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
sys.path.append(str(Path(__file__).parent.parent))

from config import settings
from src.youtube_metadata_generator import YouTubeMetadataGenerator

try:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    import pickle
    YOUTUBE_API_AVAILABLE = True
except ImportError:
    YOUTUBE_API_AVAILABLE = False
    print("Warning: YouTube API dependencies not installed")


class YouTubeUploader:
    """Upload videos to YouTube using the Data API"""
    
    SCOPES = [
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube.force-ssl",
        "https://www.googleapis.com/auth/yt-analytics.readonly",
    ]
    
    def __init__(self, use_ai_metadata=True):
        if not YOUTUBE_API_AVAILABLE:
            raise ImportError("YouTube API dependencies not installed. Run: pip install google-api-python-client google-auth-oauthlib")
        
        self.credentials = None
        self.youtube = None
        self.use_ai_metadata = use_ai_metadata
        self.metadata_generator = YouTubeMetadataGenerator() if use_ai_metadata else None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with YouTube API"""
        creds = None
        token_file = settings.PROJECT_ROOT / "token.pickle"
        
        # Load saved credentials
        if token_file.exists():
            with open(token_file, 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not Path(settings.YOUTUBE_CLIENT_SECRETS).exists():
                    raise FileNotFoundError(
                        f"YouTube client secrets file not found: {settings.YOUTUBE_CLIENT_SECRETS}\n"
                        "Please download from Google Cloud Console and save as client_secrets.json"
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    settings.YOUTUBE_CLIENT_SECRETS,
                    self.SCOPES
                )
                creds = flow.run_console()
            
            # Save credentials for next run
            with open(token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        self.credentials = creds
        self.youtube = build('youtube', 'v3', credentials=creds)
        print("[OK] Successfully authenticated with YouTube API")
    
    def upload_video(self, video_path: Path, problem: Dict, 
                    publish_at: Optional[str] = None) -> Optional[str]:
        """
        Upload a video to YouTube
        
        Args:
            video_path: Path to video file
            problem: Problem dictionary with metadata
            publish_at: Optional scheduled publish time (ISO 8601 format)
            
        Returns:
            Video ID if successful, None otherwise
        """
        if not video_path.exists():
            print(f"[ERROR] Video file not found: {video_path}")
            return None
        
        # Generate AI-optimized metadata if enabled
        if self.use_ai_metadata and self.metadata_generator:
            print("  [AI] Generating YouTube-optimized metadata...")
            ai_metadata = self.metadata_generator.generate_metadata(problem)
            
            title = ai_metadata['title']
            description = ai_metadata['description']
            hashtags_str = ai_metadata.get('hashtags', '')
            
            # Append hashtags to description
            description = f"{description}\n\n{hashtags_str}"
        else:
            # Fallback to basic metadata
            category = problem.get('category', 'math').lower()
            category_labels = {
                'geometry': 'Math Short',
                'algebra': 'Math Short',
                'probability': 'Math Short',
                'number_theory': 'Math Short',
                'combinatorics': 'Math Short',
                'logic_puzzles': 'Math Short',
                'dsa': 'CS Short',
                'chemistry': 'Chemistry Short',
                'physics': 'Physics Short'
            }
            label = category_labels.get(category, 'Short')
            
            # Use hook as title — never expose the internal problem_id
            hook = problem.get('hook', '') or problem.get('title', 'Math Challenge')
            title = hook[:97] + ('...' if len(hook) > 97 else '')
            description = self._generate_description(problem)
        
        tags = settings.YOUTUBE_TAGS + problem.get('tags', [])
        
        # Video body
        body = {
            'snippet': {
                'title': title[:100],  # YouTube title limit
                'description': description[:5000],  # YouTube description limit
                'tags': tags[:500],  # YouTube tags limit
                'categoryId': settings.YOUTUBE_CATEGORY_ID
            },
            'status': {
                'privacyStatus': settings.YOUTUBE_PRIVACY_STATUS,
                'selfDeclaredMadeForKids': False,
            }
        }
        
        # Add scheduled publish time if provided
        if publish_at:
            body['status']['publishAt'] = publish_at
            body['status']['privacyStatus'] = 'private'
        
        print(f"\n{'='*60}")
        print(f"Uploading to YouTube: {title}")
        print(f"Privacy: {body['status']['privacyStatus']}")
        print(f"{'='*60}\n")
        
        try:
            # Create media upload
            media = MediaFileUpload(
                str(video_path),
                chunksize=-1,
                resumable=True,
                mimetype='video/mp4'
            )
            
            # Execute upload
            request = self.youtube.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )
            
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    print(f"Upload progress: {progress}%")
            
            video_id = response['id']
            video_url = f"https://youtube.com/shorts/{video_id}"
            
            print(f"\n[OK] Upload successful!")
            print(f"Video ID: {video_id}")
            print(f"URL: {video_url}")
            
            return video_id
            
        except HttpError as e:
            print(f"[ERROR] YouTube API error: {e}")
            return None
        except Exception as e:
            print(f"[ERROR] Upload error: {str(e)}")
            return None
    
    def _generate_description(self, problem: Dict) -> str:
        """Generate video description from problem data"""
        cat = problem.get('category', 'math').title()
        description = f"""{problem.get('hook', '')}

{problem.get('problem_statement', '')}

Drop your answer in the comments!
Subscribe for daily math shorts.

#Shorts #Math #MathShorts #{cat} #Education #STEM #MathPuzzle #Brain #Learning #FYP #ForYouPage"""
        return description
    
    def batch_upload(self, videos: list[tuple[Path, Dict]]) -> list[str]:
        """
        Upload multiple videos
        
        Args:
            videos: List of (video_path, problem_dict) tuples
            
        Returns:
            List of successfully uploaded video IDs
        """
        video_ids = []
        
        for video_path, problem in videos:
            video_id = self.upload_video(video_path, problem)
            
            if video_id:
                video_ids.append(video_id)
            else:
                print(f"[WARNING] Skipping {problem['id']} due to upload failure")
        
        print(f"\n{'='*60}")
        print(f"Batch upload complete!")
        print(f"Successful: {len(video_ids)}/{len(videos)}")
        print(f"{'='*60}\n")
        
        return video_ids
    
    def update_video(self, video_id: str, title: Optional[str] = None,
                    description: Optional[str] = None,
                    tags: Optional[list] = None) -> bool:
        """Update video metadata"""
        try:
            # Get current video data
            video = self.youtube.videos().list(
                part='snippet',
                id=video_id
            ).execute()
            
            if not video.get('items'):
                print(f"[ERROR] Video {video_id} not found")
                return False
            
            snippet = video['items'][0]['snippet']
            
            # Update fields
            if title:
                snippet['title'] = title
            if description:
                snippet['description'] = description
            if tags:
                snippet['tags'] = tags
            
            # Update video
            self.youtube.videos().update(
                part='snippet',
                body={
                    'id': video_id,
                    'snippet': snippet
                }
            ).execute()
            
            print(f"[OK] Video {video_id} updated successfully")
            return True
            
        except HttpError as e:
            print(f"[ERROR] Update error: {e}")
            return False


# Example usage
if __name__ == "__main__":
    print("YouTube Uploader Test")
    print("=" * 60)
    
    # Check if credentials exist
    if not Path(settings.YOUTUBE_CLIENT_SECRETS).exists():
        print("\n[WARNING] YouTube credentials not found!")
        print("\nTo set up YouTube API:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project and enable YouTube Data API v3")
        print("3. Create OAuth 2.0 credentials")
        print("4. Download client secrets as 'client_secrets.json'")
        print("5. Place in project root directory")
    else:
        try:
            uploader = YouTubeUploader()
            print("\n[OK] YouTube uploader initialized successfully")
            print("Ready to upload videos!")
        except Exception as e:
            print(f"\n[ERROR] Initialization error: {e}")
