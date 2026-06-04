import os
import re
from src.embedder import ImageEmbedder
from src.indexer import Indexer

def run():
    print("Initializing services...")
    embedder = ImageEmbedder()
    indexer = Indexer()
    
    images_dir = "d:/Img_trecker/data"
    default_sender = "kee nova"
    default_chat = "KEE NOVA"
    
    print(f"Scanning {images_dir} for WhatsApp images...")
    
    indexed_count = 0
    # Regex to extract date and time from WhatsApp Image filename
    # Example: WhatsApp Image 2026-05-29 at 1.43.05 PM.jpeg
    pattern = re.compile(r'WhatsApp Image (\d{4}-\d{2}-\d{2}) at (\d{1,2}\.\d{2}\.\d{2}\s+[APM]{2})', re.IGNORECASE)
    
    for filename in os.listdir(images_dir):
        if not (filename.lower().endswith('.jpeg') or filename.lower().endswith('.jpg') or filename.lower().endswith('.png')):
            continue
            
        date_str = "Unknown Date"
        time_str = "Unknown Time"
        
        match = pattern.search(filename)
        if match:
            date_str = match.group(1)
            time_str = match.group(2).replace('.', ':') # Convert 1.43.05 to 1:43:05
            
        meta = {
            "filename": filename,
            "sender": default_sender,
            "date": date_str,
            "time": time_str,
            "chat_name": default_chat
        }
        
        image_path = os.path.join(images_dir, filename)
        print(f"Embedding {filename}...")
        vector = embedder.embed_image(image_path)
        if vector is not None:
            # We bypass the parser and add directly
            success = indexer.add_record(meta, vector)
            if success:
                indexed_count += 1
                print(f"Successfully indexed {filename}")
            else:
                print(f"Skipped {filename} (might already exist)")
                
    indexer.save_index()
    print("FAISS index saved successfully.")

if __name__ == "__main__":
    run()
