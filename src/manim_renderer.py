"""
Manim video rendering module
"""
import subprocess
from pathlib import Path
from typing import Optional
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import settings


class ManimRenderer:
    """Render Manim scripts to videos"""
    
    def __init__(self):
        self.quality = settings.MANIM_QUALITY
        self.output_dir = settings.VIDEOS_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def render_script(self, script_file: Path, problem_id: str, 
                     quality: Optional[str] = None) -> Optional[Path]:
        """
        Render a Manim script to video
        
        Args:
            script_file: Path to the Python script
            problem_id: Problem identifier
            quality: Override default quality (-ql, -qm, -qh, -qk)
            
        Returns:
            Path to rendered video file, or None if rendering failed
        """
        quality_flag = quality or self.quality
        
        print(f"\n{'='*60}")
        print(f"Rendering: {problem_id}")
        print(f"Script: {script_file}")
        print(f"Quality: {quality_flag}")
        print(f"{'='*60}\n")
        
        # Manim command
        # Format: manim -qh --format=mp4 --media_dir=output script.py ClassName
        cmd = [
            "manim",
            quality_flag,
            "--format=mp4",
            f"--media_dir={self.output_dir.parent}",
            "--fps=60",
            "--resolution=1080,1920",  # Vertical for YouTube Shorts
            str(script_file),
            f"MathShort_{problem_id}"
        ]
        
        try:
            # Run manim (600s timeout — hangs cause OOM in WSL2)
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=script_file.parent,
                timeout=600
            )
            
            if result.returncode == 0:
                print("✓ Rendering completed successfully!")
                
                # Find the output video
                video_file = self._find_output_video(problem_id)
                
                if video_file:
                    print(f"✓ Video saved to: {video_file}")
                    return video_file
                else:
                    print("⚠ Warning: Could not locate output video file")
                    return None
            else:
                print(f"✗ Rendering failed!")
                print(f"Error: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            print("✗ Manim render timed out (>600s) — killed")
            return None
        except FileNotFoundError:
            print("✗ Manim not found! Please install manim:")
            print("  pip install manim")
            return None
        except Exception as e:
            print(f"✗ Rendering error: {str(e)}")
            return None
    
    def _find_output_video(self, problem_id: str) -> Optional[Path]:
        """
        Find the rendered video file
        Manim outputs to media/videos/[script_name]/[quality]/[scene_name].mp4
        """
        # Search in the videos output directory
        video_name = f"MathShort_{problem_id}.mp4"
        
        # Search recursively for the video file
        for video_file in self.output_dir.parent.rglob(video_name):
            return video_file
        
        return None
    
    def batch_render(self, script_files: list[Path], problem_ids: list[str]) -> list[Path]:
        """
        Render multiple scripts
        
        Args:
            script_files: List of script file paths
            problem_ids: List of corresponding problem IDs
            
        Returns:
            List of successfully rendered video paths
        """
        videos = []
        
        for script_file, problem_id in zip(script_files, problem_ids):
            video_path = self.render_script(script_file, problem_id)
            
            if video_path:
                videos.append(video_path)
            else:
                print(f"⚠ Skipping {problem_id} due to rendering failure")
        
        print(f"\n{'='*60}")
        print(f"Batch rendering complete!")
        print(f"Successful: {len(videos)}/{len(script_files)}")
        print(f"{'='*60}\n")
        
        return videos
    
    def get_video_info(self, video_path: Path) -> dict:
        """Get information about a rendered video"""
        if not video_path.exists():
            return {"error": "Video file not found"}
        
        try:
            # Use ffprobe to get video info
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                str(video_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                import json
                info = json.loads(result.stdout)
                
                # Extract key information
                video_info = {
                    "path": str(video_path),
                    "size_mb": video_path.stat().st_size / (1024 * 1024),
                    "duration": float(info.get("format", {}).get("duration", 0)),
                }
                
                return video_info
            else:
                return {"error": "Could not get video info"}
                
        except Exception as e:
            return {"error": str(e)}


# Example usage
if __name__ == "__main__":
    renderer = ManimRenderer()
    
    # Test with a script if it exists
    test_script = settings.SCRIPTS_DIR / "geo_001.py"
    
    if test_script.exists():
        print("Testing video rendering...")
        video = renderer.render_script(test_script, "geo_001")
        
        if video:
            info = renderer.get_video_info(video)
            print(f"\nVideo Info: {info}")
    else:
        print(f"No test script found at {test_script}")
        print("Run script_builder.py first to generate a test script.")
