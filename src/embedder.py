import os
import numpy as np
import requests
from dotenv import load_dotenv
import time

# Load variables from .env file
load_dotenv()

class ImageEmbedder:
    def __init__(self, model_id="openai/clip-vit-base-patch32"):
        """
        Initializes the True AI Cloud Embedder using Hugging Face Inference API.
        This offloads all heavy processing to the cloud.
        """
        print("Loading True AI Cloud Embedder (Hugging Face API)...")
        self.api_url = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{model_id}"
        self.api_token = os.getenv("HF_API_TOKEN", "")
        
        if not self.api_token or self.api_token == "YOUR_HUGGINGFACE_TOKEN_HERE":
            print("WARNING: HF_API_TOKEN is not set in .env. Image embedding will fail.")

    def embed_image(self, image_path: str) -> np.ndarray:
        """
        Sends the image securely to Hugging Face, runs it through the CLIP AI model,
        and returns the 512-dimensional semantic vector.
        """
        if not self.api_token or self.api_token == "YOUR_HUGGINGFACE_TOKEN_HERE":
            print("ERROR: Hugging Face API token is missing in .env file!")
            return None
            
        headers = {"Authorization": f"Bearer {self.api_token}"}
        
        try:
            with open(image_path, "rb") as f:
                data = f.read()
            
            # Hugging Face models sometimes sleep, so we try up to 3 times
            for attempt in range(3):
                response = requests.post(self.api_url, headers=headers, data=data)
                
                if response.status_code == 200:
                    output = response.json()
                    
                    # Flatten the JSON response into a 1D numpy array
                    vector = np.array(output, dtype='float32').flatten()
                    
                    if len(vector) == 512:
                        # Normalize vector (critical for FAISS similarity)
                        vector = vector / np.linalg.norm(vector)
                        return vector
                    else:
                        print(f"Unexpected vector size: {len(vector)}")
                        return None
                        
                elif response.status_code == 503:
                    print("AI Model is waking up on Hugging Face... waiting 10 seconds.")
                    time.sleep(10)
                    continue
                else:
                    print(f"API Error {response.status_code}: {response.text}")
                    return None
                    
            print("Failed to get embedding after 3 attempts.")
            return None
            
        except Exception as e:
            print(f"Error processing {image_path}: {e}")
            return None

if __name__ == "__main__":
    embedder = ImageEmbedder()
    print("Cloud Embedder initialized.")
