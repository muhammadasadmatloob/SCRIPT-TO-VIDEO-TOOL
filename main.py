import os
import re
import torch
from voice_generator import VoiceGenerator
from image_generator import ImageGenerator
from animation_generator import AnimationGenerator
from video_editor import VideoEditor

class YoutubeAgent:
    def __init__(self, script_path):
        self.script_path = script_path
        self.voice = VoiceGenerator()
        self.image = ImageGenerator()
        self.animator = AnimationGenerator()
        self.stitcher = VideoEditor()

    def process(self):
        if not os.path.exists(self.script_path):
            print(f"❌ Script file not found at: {os.path.abspath(self.script_path)}")
            return

        with open(self.script_path, "r", encoding="utf-8") as f:
            # Use a more robust split that ignores case and extra spaces
            scenes = [s for s in re.split(r"\[SCENE\s*\d*\]", f.read(), flags=re.IGNORECASE) if s.strip()]

        for i, scene_data in enumerate(scenes):
            scene_num = i + 1
            print(f"\n🎥 --- PRODUCTION: Scene {scene_num} ---")
            
            try:
                # 1. Improved Regex Parsing
                audio_match = re.search(r"AUDIO:(.*?)PROMPT:", scene_data, re.S | re.I)
                prompt_match = re.search(r"PROMPT:(.*)", scene_data, re.S | re.I)

                if not audio_match or not prompt_match:
                    print(f"⚠️ Skipping Scene {scene_num}: Incorrect format (Missing AUDIO/PROMPT tags)")
                    continue

                audio_text = audio_match.group(1).strip()
                image_prompt = prompt_match.group(1).strip()

                # 2. Sequential Generation
                print(f"🎙️ Generating Voice...")
                self.voice.generate_voice(audio_text, scene_num)
                
                print(f"🎨 Generating Image...")
                self.image.generate_image(image_prompt, scene_num)
                
                # Update extensions to match your actual generator outputs
                audio_p = f"audio/scene_{scene_num}.mp3" 
                image_p = f"images/scene_{scene_num}.png"
                
                # 3. Animate
                if os.path.exists(audio_p) and os.path.exists(image_p):
                    print(f"🎬 Animating...")
                    self.animator.animate_image(image_p, audio_p, audio_text, scene_num)
                else:
                    print(f"⚠️ Files missing for Scene {scene_num} (Audio: {os.path.exists(audio_p)}, Image: {os.path.exists(image_p)})")

                # 4. Clear memory for the next SD generation
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

            except Exception as e:
                print(f"❌ Scene {scene_num} Critical Failure: {e}")

        print("\n🎬 --- FINAL ASSEMBLY: Stitching Scenes ---")
        self.stitcher.combine_scenes()
        print("\n✅ PROCESS COMPLETE: Video saved in 'final/' folder.")

if __name__ == "__main__":
    agent = YoutubeAgent("script.txt")
    agent.process()