import os
from src.parser import parse_whatsapp_chat
from src.embedder import ImageEmbedder
from src.indexer import Indexer

def run():
    print("Initializing services...")
    embedder = ImageEmbedder()
    indexer = Indexer()
    
    txt_filepath = "d:/Img_trecker/data/chat.txt"
    images_dir = "d:/Img_trecker/data"
    
    print("Parsing chat log...")
    metadata_list = parse_whatsapp_chat(txt_filepath, "Dummy Group")
    
    indexed_count = 0
    for meta in metadata_list:
        image_path = os.path.join(images_dir, meta['filename'])
        if os.path.exists(image_path):
            print(f"Embedding {meta['filename']}...")
            vector = embedder.embed_image(image_path)
            if vector is not None:
                success = indexer.add_record(meta, vector)
                if success:
                    indexed_count += 1
                    print(f"Successfully indexed {meta['filename']}")
                else:
                    print(f"Skipped {meta['filename']} (might already exist)")
        else:
            print(f"Warning: Image file not found: {image_path}")
            
    indexer.save_index()
    print(f"Done! Indexed {indexed_count} images.")

if __name__ == "__main__":
    run()
