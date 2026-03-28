import requests
import base64
import os

class ImageGenerator:
    def __init__(self):
        # Ensure your WebUI is running with the --api flag
        self.url = "http://127.0.0.1:7860/sdapi/v1/txt2img"
        self.character_seed = 42 
        os.makedirs("images", exist_ok=True)

    def generate_image(self, scene_description, scene_number):
        """
        Generates ultra-realistic 9:16 images for YouTube Shorts.
        Injects photography-specific tokens to prevent the 'AI look'.
        """
        
        # PHOTOGRAPHY ENGINE: These tokens force the AI to simulate a real camera
        realism_tokens = (
            "raw photo, candid shot, 8k uhd, Fujifilm XT4, 35mm lens, f/1.8, "
            "highly detailed skin texture, natural pores, subtle imperfections, "
            "cinematic lighting, film grain, depth of field"
        )
        
        # ANTI-AI ENGINE: Specifically targets 'digital' artifacts
        negative_tokens = (
            "unrealistic, (visual art, cartoon, anime, 3d, render, illustration:1.3), "
            "plastic skin, smooth face, airbrushed, digital painting, makeup, "
            "cloned face, gross proportions, malformed limbs, (low quality, worst quality:1.4)"
        )

        payload = {
            "prompt": f"{realism_tokens}, {scene_description}",
            "negative_prompt": negative_tokens,
            "steps": 30,              # 30 steps provide enough 'texture' to look real
            "width": 576,             # Standard 9:16 Width for SDXL/SD1.5
            "height": 1024,           # Standard 9:16 Height
            "sampler_name": "Euler a", # Most compatible; change to 'DPM++ 2M Karras' if supported
            "cfg_scale": 6.0,         # Balanced for realism (too high makes it look 'glowy')
            "seed": self.character_seed, 
            "subseed": scene_number,  # Slight variation per scene while keeping face consistent
            "subseed_strength": 0.12, 
            "enable_hr": False        # Keep False for speed; upscale in post-production
        }
        
        print(f"🎨 Generating Realistic Scene {scene_number}...")
        
        try:
            # Increased timeout to 600s for high-res generation
            response = requests.post(self.url, json=payload, timeout=600)
            
            # Check for 422 or other errors
            if response.status_code == 422:
                print("❌ Error 422: Parameter mismatch. Try lowering resolution to 448x768.")
                return False
                
            response.raise_for_status()
            result = response.json()
            
            if "images" in result:
                image_path = f"images/scene_{scene_number}.png"
                with open(image_path, "wb") as f:
                    f.write(base64.b64decode(result["images"][0]))
                print(f"✅ Scene {scene_number} saved to {image_path}")
                return True
                
        except Exception as e:
            print(f"❌ Image Error: {e}")
            return False

# --- EXAMPLE USAGE ---
if __name__ == "__main__":
    gen = ImageGenerator()
    
    # Use "environmental" descriptions for the best realism
    crime_scene = (
        "a tired detective in a messy office, smoke in the air, "
        "harsh desk lamp lighting, cinematic shadows, messy desk"
    )
    
    gen.generate_image(crime_scene, 1)