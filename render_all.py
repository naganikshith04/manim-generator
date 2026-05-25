"""
Batch Video Rendering Script
Renders all pending Manim scripts to MP4 videos
Optimized for YouTube Shorts (1080x1920, vertical format)
"""

import os
import subprocess
import json
from pathlib import Path
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class VideoRenderer:
    def __init__(self):
        self.scripts_dir = Path("output/scripts")
        self.videos_dir = Path("output/videos")
        self.videos_dir.mkdir(parents=True, exist_ok=True)
        
        # Tracking
        self.rendered_log = Path("output/rendered_videos.json")
        self.rendered_videos = self.load_rendered_log()
    
    def load_rendered_log(self):
        """Load list of already rendered videos"""
        if self.rendered_log.exists():
            with open(self.rendered_log, 'r') as f:
                return json.load(f)
        return []
    
    def save_rendered_log(self):
        """Save rendered videos log"""
        with open(self.rendered_log, 'w') as f:
            json.dump(self.rendered_videos, f, indent=2)
    
    def is_already_rendered(self, script_name):
        """Check if script was already rendered"""
        return script_name in self.rendered_videos
    
    def get_pending_scripts(self):
        """Get list of scripts that haven't been rendered yet"""
        if not self.scripts_dir.exists():
            logging.warning(f"Scripts directory not found: {self.scripts_dir}")
            return []
        
        all_scripts = list(self.scripts_dir.glob("*.py"))
        pending = [s for s in all_scripts if not self.is_already_rendered(s.name)]
        
        logging.info(f"Found {len(all_scripts)} total scripts")
        logging.info(f"Found {len(pending)} pending scripts to render")
        
        return pending
    
    def render_script(self, script_path):
        """Render a single Manim script to video"""
        script_name = script_path.name
        video_name = script_name.replace('.py', '.mp4')
        
        logging.info(f"Rendering: {script_name}")
        
        try:
            # Render with Manim
            # -qh = high quality (1080p)
            # --format mp4 = output format
            # --fps 30 = 30 frames per second
            # -v WARNING = reduce log verbosity
            
            cmd = [
                "manim",
                "-qh",                    # High quality (1080p)
                "--format", "mp4",        # MP4 output
                "--fps", "30",            # 30 FPS
                "-v", "WARNING",          # Less verbose
                "--media_dir", str(self.videos_dir.parent),
                str(script_path),
                "ProblemScene"            # Default scene class name
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout per video
            )
            
            if result.returncode == 0:
                logging.info(f"✓ Success: {script_name}")
                
                # Mark as rendered
                self.rendered_videos.append(script_name)
                self.save_rendered_log()
                
                return {
                    'script': script_name,
                    'video': video_name,
                    'status': 'success',
                    'timestamp': datetime.now().isoformat()
                }
            else:
                logging.error(f"✗ Failed: {script_name}")
                logging.error(f"Error: {result.stderr}")
                
                return {
                    'script': script_name,
                    'status': 'failed',
                    'error': result.stderr,
                    'timestamp': datetime.now().isoformat()
                }
                
        except subprocess.TimeoutExpired:
            logging.error(f"✗ Timeout: {script_name} (took > 10 minutes)")
            return {
                'script': script_name,
                'status': 'timeout',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            logging.error(f"✗ Error rendering {script_name}: {str(e)}")
            return {
                'script': script_name,
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def render_all(self):
        """Render all pending scripts"""
        logging.info("="*80)
        logging.info("BATCH VIDEO RENDERING STARTED")
        logging.info("="*80)
        
        scripts = self.get_pending_scripts()
        
        if not scripts:
            logging.info("No scripts to render!")
            return {'total': 0, 'success': 0, 'failed': 0, 'results': []}
        
        results = []
        success_count = 0
        
        for i, script in enumerate(scripts, 1):
            logging.info(f"\n[{i}/{len(scripts)}] Processing: {script.name}")
            
            result = self.render_script(script)
            results.append(result)
            
            if result['status'] == 'success':
                success_count += 1
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = Path(f"output/render_results_{timestamp}.json")
        
        summary = {
            'timestamp': timestamp,
            'total': len(scripts),
            'success': success_count,
            'failed': len(scripts) - success_count,
            'results': results
        }
        
        with open(results_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Print summary
        logging.info("\n" + "="*80)
        logging.info("RENDERING COMPLETE")
        logging.info("="*80)
        logging.info(f"Total scripts: {len(scripts)}")
        logging.info(f"Successful: {success_count}")
        logging.info(f"Failed: {len(scripts) - success_count}")
        logging.info(f"Success rate: {success_count/len(scripts)*100:.1f}%")
        logging.info(f"Results saved: {results_file}")
        logging.info("="*80)
        
        return summary

def main():
    """Main entry point"""
    renderer = VideoRenderer()
    summary = renderer.render_all()
    
    # Exit with error code if too many failures
    if summary['total'] > 0:
        success_rate = summary['success'] / summary['total']
        if success_rate < 0.7:  # Less than 70% success
            logging.error("Low success rate - exiting with error code")
            exit(1)
    
    exit(0)

if __name__ == "__main__":
    main()
