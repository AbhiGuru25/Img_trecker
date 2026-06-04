import os
import numpy as np
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class Indexer:
    def __init__(self):
        """
        Initializes the Supabase Cloud Database client.
        """
        url: str = os.getenv("SUPABASE_URL", "")
        key: str = os.getenv("SUPABASE_KEY", "")
        
        if not url or not key or url == "YOUR_SUPABASE_PROJECT_URL_HERE":
            print("WARNING: Supabase credentials missing in .env")
            self.supabase = None
        else:
            self.supabase: Client = create_client(url, key)
            print("Connected to Supabase Cloud Database.")

    def add_record(self, metadata: dict, vector: np.ndarray):
        """
        Adds a record and its vector embedding directly to Supabase.
        """
        if self.supabase is None:
            print("Error: Supabase is not configured.")
            return False
            
        if vector is None:
            return False
            
        try:
            # Convert numpy array to standard Python list for JSON serialization
            vector_list = vector.tolist()
            
            self.supabase.table("image_index").insert({
                "filename": metadata['filename'],
                "sender": metadata.get('sender', ''),
                "date": metadata.get('date', ''),
                "time": metadata.get('time', ''),
                "chat_name": metadata.get('chat_name', ''),
                "embedding": vector_list
            }).execute()
            
            return True
            
        except Exception as e:
            # This will catch duplicate constraints (filename + chat_name)
            # as well as any network issues
            print(f"Supabase Insert Error (likely a duplicate file): {e}")
            return False

    def save_index(self):
        # Supabase is a cloud database, so it saves automatically!
        pass

    def search(self, query_vector: np.ndarray, top_k=5):
        """
        Searches the Supabase database using the pgvector match_images function.
        """
        if self.supabase is None:
            print("Error: Supabase is not configured.")
            return []
            
        vector_list = query_vector.tolist()
        
        try:
            # Call the stored procedure (RPC) we created in Supabase
            response = self.supabase.rpc('match_images', {
                'query_embedding': vector_list,
                'match_threshold': 0.70, # Only return matches with >70% similarity
                'match_count': top_k
            }).execute()
            
            return response.data
            
        except Exception as e:
            print(f"Supabase Search Error: {e}")
            return []

    def get_recent_images(self, limit=50):
        """
        Fetches the most recently added images from Supabase.
        """
        if self.supabase is None:
            return []
            
        try:
            # We only select metadata columns, NOT the heavy 512-dim embedding
            response = self.supabase.table("image_index") \
                .select("id, filename, sender, date, time, chat_name") \
                .order("id", desc=True) \
                .limit(limit) \
                .execute()
                
            return response.data
        except Exception as e:
            print(f"Supabase Get Recent Error: {e}")
            return []

if __name__ == "__main__":
    indexer = Indexer()
    print("Supabase Indexer ready.")
