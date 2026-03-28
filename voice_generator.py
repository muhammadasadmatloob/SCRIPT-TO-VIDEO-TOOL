import os
import asyncio
import edge_tts
import gc
from pydub import AudioSegment, effects

class VoiceGenerator:
    def __init__(self):
        os.makedirs("audio", exist_ok=True)

    def generate_voice(self, text, scene_number):
        output_path = f"audio/scene_{scene_number}.mp3"

        try:
            async def _speak():
                # VOICE: 'en-US-BrianNeural' is the best for 'Serious/Mystery' content.
                # RATE: +12% keeps it snappy for Shorts.
                # PITCH: -3Hz gives that "True Crime" bassy/authoritative grit.
                communicate = edge_tts.Communicate(
                    text,
                    "en-US-BrianNeural", 
                    rate="+12%",      
                    pitch="-3Hz",     
                    volume="+15%"
                )
                await communicate.save(output_path)

            asyncio.run(_speak())

            # Load audio for "Crime Documentary" Post-Processing
            seg = AudioSegment.from_file(output_path)

            # 1. The "Crime" EQ:
            # We boost the low-end slightly and cut the 'hiss' (high-end)
            # This makes the narrator sound like he's in a dark studio.
            seg = seg.low_pass_filter(7000)

            # 2. Aggressive Dynamics (The "Narration Pop")
            # This ensures the voice is NEVER drowned out by sirens or background music.
            seg = effects.compress_dynamic_range(
                seg,
                threshold=-16.0,
                ratio=5.0,
                attack=2.0,
                release=80.0
            )

            # 3. Mastering for Mobile Devices
            # Shorts are often watched on phone speakers; this keeps the voice crisp.
            seg = effects.normalize(seg, headroom=0.5)

            # 4. Rapid-Fire Pacing
            # 300ms silence - even shorter than before! 
            # In Crime Shorts, if the talking stops, the tension drops. 
            silence = AudioSegment.silent(
                duration=300, 
                frame_rate=seg.frame_rate
            ).set_channels(seg.channels)

            final_audio = seg + silence

            final_audio.export(
                output_path,
                format="mp3",
                bitrate="192k"
            )

            gc.collect()

            print(f"🎙️ Crime Narrator Scene {scene_number} Produced")
            return output_path

        except Exception as e:
            print(f"❌ Voice Error Scene {scene_number}: {e}")
            return None