import os
import re
from moviepy.editor import (
    VideoFileClip, AudioFileClip, ImageClip, 
    concatenate_videoclips, CompositeAudioClip
)
from moviepy.audio.fx.all import audio_loop, audio_fadeout

class VideoEditor:
    def __init__(self):
        os.makedirs("final", exist_ok=True)
        self.bg_music = r"D:\Python (Projects)\Project02\youtube_ai_agent\background music\background_music.mp3"
        # Your specific thumbnail path
        self.thumbnail_path = r"D:\Python (Projects)\Project02\youtube_ai_agent\thumbnail\thumbnail.png"
        
        self.width = 1080
        self.height = 1920

    def combine_scenes(self):
        video_files = sorted(
            [f for f in os.listdir("videos") if f.endswith(".mp4")], 
            key=lambda x: int(re.findall(r'\d+', x)[0])
        )
        
        if not video_files:
            print("❌ STITCHING ERROR: No scenes found.")
            return

        clips = []
        for f in video_files:
            clip = VideoFileClip(os.path.join("videos", f))
            # Ensure 9:16 consistency
            if clip.size != (self.width, self.height):
                clip = clip.resize(height=self.height)
                if clip.w > self.width:
                    clip = clip.crop(x_center=clip.w/2, width=self.width)
            clips.append(clip)
        
        # --- NEW: ADD THUMBNAIL AT THE END ---
        if os.path.exists(self.thumbnail_path):
            print("🖼️ Adding thumbnail stinger to the end...")
            # Set duration to 0.5 seconds (less than 1 sec as requested)
            thumbnail_clip = (ImageClip(self.thumbnail_path)
                              .set_duration(0.5)
                              .resize(height=self.height))
            
            # Center crop thumbnail if it's not 9:16
            if thumbnail_clip.w > self.width:
                thumbnail_clip = thumbnail_clip.crop(x_center=thumbnail_clip.w/2, width=self.width)
            elif thumbnail_clip.w < self.width:
                thumbnail_clip = thumbnail_clip.resize(width=self.width)
                
            clips.append(thumbnail_clip)
        else:
            print(f"⚠️ Warning: Thumbnail not found at {self.thumbnail_path}")

        # 1. Concatenate all scenes + thumbnail
        final_video = concatenate_videoclips(clips, method="compose")
        
        # 2. Audio Mixing
        narrator = final_video.audio.volumex(1.4) if final_video.audio else None

        if os.path.exists(self.bg_music):
            bg = AudioFileClip(self.bg_music)
            # Loop music for full duration (including the thumbnail time)
            bg = audio_loop(bg, duration=final_video.duration).volumex(0.15)
            bg = audio_fadeout(bg, 1.5) # Smooth fade during the thumbnail
            
            final_audio = CompositeAudioClip([narrator, bg]) if narrator else bg
            final_video = final_video.set_audio(final_audio)

        # 3. Export
        output_name = "final/final_mystery_short.mp4"
        final_video.write_videofile(
            output_name, 
            fps=24, 
            codec="libx264", 
            audio_codec="aac",
            bitrate="8000k",
            threads=8,
            preset="ultrafast",
            logger=None,
            temp_audiofile='temp-audio.m4a', 
            remove_temp=True
        )
        
        # Cleanup
        for c in clips:
            c.close()
        final_video.close()
        print(f"✅ Full Video Produced with Thumbnail Ending!")

if __name__ == "__main__":
    editor = VideoEditor()
    editor.combine_scenes()