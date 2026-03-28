import os
import random
from moviepy.editor import ImageClip, AudioFileClip, TextClip, CompositeVideoClip
from moviepy.config import change_settings
import moviepy.video.fx.all as vfx

# Configuration
os.environ["IMAGEIO_FFMPEG_EXE"] = r"D:\Python (Projects)\Project02\youtube_ai_agent\ffmpeg-2026-03-05-git-74cfcd1c69-full_build\bin\ffmpeg.exe"
change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe"})

class AnimationGenerator:
    def __init__(self):
        os.makedirs("videos", exist_ok=True)
        self.width = 1080 
        self.height = 1920 

    def animate_image(self, visual_path, audio_path, audio_text, scene_number):
        try:
            audio = AudioFileClip(audio_path)
            duration = audio.duration

            # 1. Base Image Setup (High-End Movie Prep)
            base_clip = ImageClip(visual_path).set_duration(duration)
            
            # We resize to 1.4x the height to create a "Safe Zone" 
            # This prevents any black bars from showing during the zoom.
            base_clip = base_clip.resize(height=self.height * 1.4)
            
            # Ensure width is also covered if the image is narrow
            if base_clip.w < self.width:
                base_clip = base_clip.resize(width=self.width * 1.4)

            # 2. THE MOVIE ANIMATION (Subtle Cinematic Zoom)
            # We choose between zooming IN or zooming OUT for variety.
            # No sliding/panning = No black edges.
            zoom_direction = random.choice(["in", "out"])
            
            if zoom_direction == "in":
                # Starts at normal size, zooms in by 15%
                base_clip = base_clip.resize(lambda t: 1 + 0.15 * (t/duration))
            else:
                # Starts 15% zoomed in, pulls back to normal
                base_clip = base_clip.resize(lambda t: 1.15 - 0.15 * (t/duration))

            # Keep the image perfectly centered at all times
            base_clip = base_clip.set_position('center')

            # 3. Brightness & Visibility (Gamma Correction)
            base_clip = base_clip.fx(vfx.gamma_corr, 0.8)

            # 4. Impactful Captions
            words = audio_text.split()
            word_clips = []
            time_per_word = duration / max(len(words), 1)

            for i, word in enumerate(words):
                txt = TextClip(
                    word.upper(), 
                    fontsize=110, 
                    color='#FFD700' if i % 4 == 0 else '#E60000', 
                    font='Impact', 
                    stroke_color='black', 
                    stroke_width=6, 
                    method='caption', 
                    size=(self.width * 0.9, None)
                )
                
                txt = (txt.set_start(i * time_per_word)
                          .set_end((i + 1) * time_per_word)
                          .set_position(('center', self.height * 0.75)))
                
                # The "Pop" animation for text
                txt = txt.resize(lambda t: 1.0 + 0.05 * (t % time_per_word))
                
                word_clips.append(txt)

            # 5. Build Final Scene
            final_scene = CompositeVideoClip(
                [base_clip] + word_clips, 
                size=(self.width, self.height)
            ).set_duration(duration).set_audio(audio)

            # 6. High-Quality Export (24fps is the cinematic standard)
            output_path = f"videos/scene_{scene_number}.mp4"
            final_scene.write_videofile(
                output_path, 
                fps=24, 
                codec="libx264", 
                audio_codec="aac", 
                logger=None,
                bitrate="10000k",
                preset="ultrafast" 
            )
            
            # Cleanup
            audio.close()
            base_clip.close()
            final_scene.close()
            
            print(f"✅ Scene {scene_number} Produced (Cinematic Zoom)")
            return output_path

        except Exception as e:
            print(f"❌ Animation Error Scene {scene_number}: {e}")
            return None