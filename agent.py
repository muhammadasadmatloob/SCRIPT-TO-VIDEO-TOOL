import os
import torch
import re
from voice_generator import VoiceGenerator
from image_generator import ImageGenerator
from animation_generator import AnimationGenerator
from video_editor import VideoEditor

class YoutubeAgent:
    def __init__(self, script_file):
        self.script_file = script_file
        self.voice = VoiceGenerator()
        self.image = ImageGenerator()
        self.animator = AnimationGenerator()
        self.stitcher = VideoEditor()

    def process(self):
        if not os.path.exists(self.script_file):
            print(f"❌ Script not found: {self.script_file}")
            return

        # Improved parsing to handle different [SCENE] formats
        with open(self.script_file, "r", encoding="utf-8") as f:
            content = f.read()
            # Split by [SCENE X] and remove empty first element
            scenes = re.split(r'\[SCENE\s*\d*\]', content)[1:]

        for i, scene_data in enumerate(scenes):
            scene_num = i + 1
            print(f"\n🎥 --- PRODUCING SCENE {scene_num} ---")
            
            try:
                # Robust parsing for AUDIO and PROMPT sections
                if "AUDIO:" not in scene_data or "PROMPT:" not in scene_data:
                    print(f"⚠️ Skipping Scene {scene_num}: Missing AUDIO or PROMPT tags.")
                    continue

                parts = scene_data.split("AUDIO:")
                sub_parts = parts[1].split("PROMPT:")
                audio_text = sub_parts[0].strip()
                image_prompt = sub_parts[1].strip()

                # 1. Generate Assets
                # Check your VoiceGenerator to see if it's .mp3 or .wav!
                audio_p = self.voice.generate_voice(audio_text, scene_num) 
                self.image.generate_image(image_prompt, scene_num)
                
                image_p = f"images/scene_{scene_num}.png"
                
                # 2. Animate (Only if assets exist)
                if os.path.exists(image_p) and audio_p and os.path.exists(audio_p):
                    self.animator.animate_image(image_p, audio_p, audio_text, scene_num)
                else:
                    print(f"❌ Assets missing for Scene {scene_num}")

                # 3. Clear VRAM for Stable Diffusion speed
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

            except Exception as e:
                print(f"❌ Scene {scene_num} critical failure: {e}")

        # 4. Final Stitching
        print("\n🎬 --- FINAL STITCHING ---")
        self.stitcher.combine_scenes()
        
        # 5. Safe Cleanup
        # self.cleanup_scenes() # Uncomment this once you are sure the video is perfect!

    def cleanup_scenes(self):
        print("🗑️ Cleaning up scene temp files...")
        folders = ['audio', 'images', 'videos']
        for folder in folders:
            if os.path.exists(folder):
                for file in os.listdir(folder):
                    try:
                        os.remove(os.path.join(folder, file))
                    except Exception as e:
                        print(f"Could not delete {file}: {e}")

if __name__ == "__main__":
    # Ensure your script.txt uses [SCENE] tags correctly
    agent = YoutubeAgent("script.txt")
    agent.process()