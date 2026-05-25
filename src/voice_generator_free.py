"""
Free voice generation module using Edge TTS (Microsoft's free service)
No API key required - completely free!
"""
import asyncio
import subprocess
from pathlib import Path
from typing import Optional
import sys
sys.path.append(str(Path(__file__).parent.parent))

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    print("Edge TTS not installed. Install with: pip install edge-tts")

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False


class FreeVoiceGenerator:
    """Generate AI voice narration using free services"""
    
    # Best Edge TTS voices
    VOICES = {
        'female_us': 'en-US-AriaNeural',       # Clear, professional female
        'male_us': 'en-US-GuyNeural',          # Professional male
        'female_uk': 'en-GB-SoniaNeural',      # British female
        'male_uk': 'en-GB-RyanNeural',         # British male
        'female_au': 'en-AU-NatashaNeural',    # Australian female
        'male_au': 'en-AU-WilliamNeural',      # Australian male
    }
    
    def __init__(self, service='edge-tts', voice='female_us'):
        """
        Initialize free voice generator
        
        Args:
            service: 'edge-tts', 'gtts', or 'pyttsx3'
            voice: Voice name (for edge-tts) or gender for others
        """
        self.service = service
        
        if service == 'edge-tts':
            if not EDGE_TTS_AVAILABLE:
                raise ImportError("Edge TTS not installed. Run: pip install edge-tts")
            self.voice = self.VOICES.get(voice, self.VOICES['female_us'])
            
        elif service == 'gtts':
            if not GTTS_AVAILABLE:
                raise ImportError("gTTS not installed. Run: pip install gtts")
            self.voice = voice
            
        elif service == 'pyttsx3':
            if not PYTTSX3_AVAILABLE:
                raise ImportError("pyttsx3 not installed. Run: pip install pyttsx3")
            self.engine = pyttsx3.init()
            # Configure voice
            voices = self.engine.getProperty('voices')
            if 'female' in voice.lower():
                self.engine.setProperty('voice', voices[0].id)
            else:
                self.engine.setProperty('voice', voices[1].id if len(voices) > 1 else voices[0].id)
            # Set speed and volume
            self.engine.setProperty('rate', 150)  # Speed
            self.engine.setProperty('volume', 0.9)  # Volume
        else:
            raise ValueError(f"Unknown service: {service}. Use 'edge-tts', 'gtts', or 'pyttsx3'")
    
    def generate_narration(self, text: str, output_path: Path, problem_id: str) -> Path:
        """
        Generate voice narration from text
        
        Args:
            text: The narration script
            output_path: Directory to save audio file
            problem_id: Unique identifier for the problem
            
        Returns:
            Path to the generated audio file
        """
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = output_path / f"{problem_id}_narration.mp3"
        
        print(f"🎙️  Generating {self.service} narration for: {problem_id}")
        
        if self.service == 'edge-tts':
            return self._generate_edge_tts(text, output_file)
        elif self.service == 'gtts':
            return self._generate_gtts(text, output_file)
        elif self.service == 'pyttsx3':
            return self._generate_pyttsx3(text, output_file)
    
    def _generate_edge_tts(self, text: str, output_file: Path) -> Path:
        """Generate audio using Edge TTS (Best quality, free)"""
        async def _async_generate():
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(str(output_file))
        
        # Run async function
        asyncio.run(_async_generate())
        
        print(f"✓ Saved Edge TTS audio to {output_file}")
        return output_file
    
    def _generate_gtts(self, text: str, output_file: Path) -> Path:
        """Generate audio using Google TTS (Basic quality, free)"""
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save(str(output_file))
        
        print(f"✓ Saved gTTS audio to {output_file}")
        return output_file
    
    def _generate_pyttsx3(self, text: str, output_file: Path) -> Path:
        """Generate audio using pyttsx3 (Offline, free)"""
        # pyttsx3 saves as wav, we'll convert to mp3 if ffmpeg available
        wav_file = output_file.with_suffix('.wav')
        
        self.engine.save_to_file(text, str(wav_file))
        self.engine.runAndWait()
        
        # Try to convert to mp3 using ffmpeg
        try:
            subprocess.run([
                'ffmpeg', '-i', str(wav_file),
                '-codec:a', 'libmp3lame', '-qscale:a', '2',
                str(output_file), '-y'
            ], check=True, capture_output=True)
            wav_file.unlink()  # Delete wav file
            print(f"✓ Saved pyttsx3 audio to {output_file}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            # ffmpeg not available, keep as wav
            print(f"✓ Saved pyttsx3 audio to {wav_file} (install ffmpeg for mp3)")
            return wav_file
        
        return output_file
    
    def estimate_duration(self, text: str) -> float:
        """
        Estimate audio duration in seconds
        Rough estimate: ~150 words per minute
        """
        word_count = len(text.split())
        duration = (word_count / 150) * 60  # Convert to seconds
        return duration
    
    @staticmethod
    def list_edge_voices():
        """List all available Edge TTS voices"""
        if not EDGE_TTS_AVAILABLE:
            print("Edge TTS not installed. Run: pip install edge-tts")
            return
        
        async def _list_voices():
            voices = await edge_tts.list_voices()
            # Filter English voices
            en_voices = [v for v in voices if v['Locale'].startswith('en-')]
            
            print("\n🎙️  Available Edge TTS Voices (English):\n")
            for voice in en_voices[:20]:  # Show first 20
                print(f"  {voice['ShortName']:<30} - {voice['Locale']:<10} ({voice['Gender']})")
        
        asyncio.run(_list_voices())


# Quick test
def test_voice_generator():
    """Test the free voice generator"""
    print("Testing Free Voice Generator")
    print("=" * 60)
    
    test_text = """
    Here's a quick math problem for you. If a square with side length 4 
    is inscribed in a circle, what's the area between them? 
    The answer is 8 pi minus 16, which equals about 9.13 square units!
    """
    
    output_dir = Path("output/audio")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Test Edge TTS (best quality)
    if EDGE_TTS_AVAILABLE:
        print("\n1. Testing Edge TTS (Recommended)...")
        try:
            generator = FreeVoiceGenerator(service='edge-tts', voice='female_us')
            audio_file = generator.generate_narration(
                text=test_text,
                output_path=output_dir,
                problem_id="test_edge"
            )
            print(f"✓ Edge TTS test successful: {audio_file}")
        except Exception as e:
            print(f"✗ Edge TTS test failed: {e}")
    
    # Test gTTS (basic quality)
    if GTTS_AVAILABLE:
        print("\n2. Testing gTTS...")
        try:
            generator = FreeVoiceGenerator(service='gtts')
            audio_file = generator.generate_narration(
                text=test_text,
                output_path=output_dir,
                problem_id="test_gtts"
            )
            print(f"✓ gTTS test successful: {audio_file}")
        except Exception as e:
            print(f"✗ gTTS test failed: {e}")
    
    # Test pyttsx3 (offline)
    if PYTTSX3_AVAILABLE:
        print("\n3. Testing pyttsx3...")
        try:
            generator = FreeVoiceGenerator(service='pyttsx3', voice='female')
            audio_file = generator.generate_narration(
                text=test_text,
                output_path=output_dir,
                problem_id="test_pyttsx3"
            )
            print(f"✓ pyttsx3 test successful: {audio_file}")
        except Exception as e:
            print(f"✗ pyttsx3 test failed: {e}")
    
    print("\n" + "=" * 60)
    print("Test complete! Check output/audio/ folder for generated files.")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--list-voices':
        FreeVoiceGenerator.list_edge_voices()
    else:
        test_voice_generator()
