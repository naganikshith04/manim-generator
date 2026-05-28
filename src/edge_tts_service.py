"""
Custom Edge TTS Service for manim-voiceover
Integrates Microsoft Edge TTS (free) with manim-voiceover's timing system
"""
import asyncio
import hashlib
from pathlib import Path
from typing import Optional

try:
    import edge_tts
    from pydub import AudioSegment
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

try:
    from manim_voiceover.services.base import SpeechService
    MANIM_VOICEOVER_AVAILABLE = True
except ImportError:
    MANIM_VOICEOVER_AVAILABLE = False
    # Fallback if not installed yet
    class SpeechService:
        pass


class EdgeTTSService(SpeechService):
    """
    Edge TTS integration for manim-voiceover
    
    Features:
    - Free Microsoft Edge TTS voices
    - Automatic audio caching
    - Duration measurement with pydub
    - Multiple voice options (US, UK, AU accents)
    
    Usage:
        from manim import *
        from manim_voiceover import VoiceoverScene
        from src.edge_tts_service import EdgeTTSService
        
        class MyScene(VoiceoverScene):
            def construct(self):
                self.set_speech_service(EdgeTTSService(voice='female_us'))
                
                with self.voiceover(text="Hello world") as tracker:
                    self.play(Write(Text("Hello")))
    """
    
    # Available voices
    VOICES = {
        'female_us': 'en-US-AriaNeural',       # Clear, professional
        'male_us': 'en-US-GuyNeural',          # Professional male
        'female_uk': 'en-GB-SoniaNeural',      # British female
        'male_uk': 'en-GB-RyanNeural',         # British male
        'female_au': 'en-AU-NatashaNeural',    # Australian female
        'male_au': 'en-AU-WilliamNeural',      # Australian male
    }
    
    def __init__(
        self,
        voice: str = 'female_us',
        transcription_model: Optional[str] = None,  # Disabled by default
        **kwargs
    ):
        """
        Initialize Edge TTS service
        
        Args:
            voice: Voice ID from VOICES dict
            transcription_model: Whisper model for word-level timing (None = disabled)
            **kwargs: Additional arguments for base class
        """
        if not EDGE_TTS_AVAILABLE:
            raise ImportError(
                "Edge TTS not installed. Run: pip install edge-tts pydub"
            )
        
        if not MANIM_VOICEOVER_AVAILABLE:
            raise ImportError(
                "manim-voiceover not installed. Run: pip install manim-voiceover"
            )
        
        # Set voice
        self.voice_id = self.VOICES.get(voice, self.VOICES['female_us'])
        
        # Initialize base class (it will set self.cache_dir automatically)
        # Only enable transcription if explicitly requested
        if transcription_model:
            super().__init__(
                transcription_model=transcription_model,
                **kwargs
            )
        else:
            # Skip transcription (Whisper) - we don't need word-level timing yet
            super().__init__(
                transcription_model=None,
                **kwargs
            )
        
        # Now self.cache_dir is set by the base class
        # Ensure it exists
        Path(self.cache_dir).mkdir(parents=True, exist_ok=True)
    
    def generate_from_text(
        self,
        text: str,
        cache_dir: Optional[str] = None,
        path: Optional[str] = None,
        **kwargs
    ) -> dict:
        """
        Generate audio from text using Edge TTS
        
        Args:
            text: Text to convert to speech
            cache_dir: Override cache directory
            path: Override output path
            **kwargs: Additional arguments
            
        Returns:
            dict with keys:
                - 'original_audio': Path to generated audio file
                - 'word_boundaries': List of word timing data
        """
        # Determine output path
        if path is None:
            # Generate cache key from text + voice
            cache_key = hashlib.md5(
                f"{text}_{self.voice_id}".encode()
            ).hexdigest()
            
            output_dir = Path(cache_dir) if cache_dir else self.cache_dir
            output_dir.mkdir(parents=True, exist_ok=True)
            
            path = output_dir / f"{cache_key}.mp3"
        else:
            path = Path(path)
        
        # Check cache
        if path.exists():
            print(f"[OK] Using cached audio: {path.name}")
        else:
            # Generate with Edge TTS
            print(f"Generating audio with Edge TTS ({self.voice_id})...")
            asyncio.run(self._generate_tts(text, path))
            print(f"[OK] Audio saved: {path.name}")
        
        # Return format expected by manim-voiceover
        # MUST use absolute path to avoid double cache_dir prepending
        return {
            "original_audio": str(path.absolute()),
            "input_text": text,
            "input_data": text,
            "word_boundaries": []  # Edge TTS doesn't provide word boundaries
        }
    
    async def _generate_tts(self, text: str, output_path: Path):
        """Generate TTS audio file"""
        communicate = edge_tts.Communicate(text, self.voice_id)
        await communicate.save(str(output_path))
    
    def get_duration(self, audio_path: str) -> float:
        """
        Get audio duration in seconds
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Duration in seconds
        """
        try:
            audio = AudioSegment.from_file(audio_path)
            return len(audio) / 1000.0  # Convert ms to seconds
        except Exception as e:
            print(f"Warning: Could not measure duration: {e}")
            # Fallback estimate
            return 5.0


# Helper function for easy usage
def create_edge_service(voice='female_us'):
    """
    Quick helper to create EdgeTTSService
    
    Args:
        voice: Voice ID (female_us, male_us, female_uk, etc.)
        
    Returns:
        EdgeTTSService instance
    """
    return EdgeTTSService(voice=voice)


# Example usage
if __name__ == "__main__":
    print("="*70)
    print("Edge TTS Service for manim-voiceover")
    print("="*70)
    
    if not MANIM_VOICEOVER_AVAILABLE:
        print("\n⚠️  manim-voiceover not installed yet")
        print("Run: pip install manim-voiceover")
        print("\nOnce installed, you can use this service like:")
        print("""
from manim import *
from manim_voiceover import VoiceoverScene
from src.edge_tts_service import EdgeTTSService

class TestScene(VoiceoverScene):
    def construct(self):
        self.set_speech_service(EdgeTTSService(voice='female_us'))
        
        with self.voiceover(text="Hello from Edge TTS!") as tracker:
            dot = Dot()
            self.play(Create(dot))
            self.wait(tracker.duration)  # Auto-synced!
        """)
    else:
        print("\n[OK] manim-voiceover is installed!")
        print("\nAvailable voices:")
        for key, value in EdgeTTSService.VOICES.items():
            print(f"  {key:12} : {value}")
        
        print("\n" + "="*70)
        print("Quick test - Generating sample audio...")
        print("="*70)
        
        service = EdgeTTSService(voice='female_us')
        result = service.generate_from_text(
            text="This is a test of Edge TTS with manim-voiceover. Perfect synchronization!",
            cache_dir="output/test_audio"
        )
        
        duration = service.get_duration(result['original_audio'])
        print(f"\n[OK] Audio generated: {result['original_audio']}")
        print(f"[OK] Duration: {duration:.2f} seconds")
        print("\nReady to use in Manim scenes!")
