from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import shutil
import os
from pathlib import Path
from typing import List
import re

from .parser import parse_whatsapp_chat
from .embedder import ImageEmbedder
from .indexer import Indexer

app = FastAPI(title="WhatsApp Image Finder API")

# Enable CORS for Desktop App uploads
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize global components lazily or upfront
embedder = None
indexer = None

def init_services():
    global embedder, indexer
    if embedder is None:
        embedder = ImageEmbedder()
    if indexer is None:
        indexer = Indexer()

@app.on_event("startup")
async def startup_event():
    # In a real app, you might want to load models asynchronously or outside the event loop
    init_services()

# Serve static files (HTML/JS/CSS)
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Serve raw images so the Gallery can display them
data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(data_dir, exist_ok=True)
app.mount("/data", StaticFiles(directory=data_dir), name="data")

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open(os.path.join(static_dir, "index.html"), "r") as f:
        return f.read()

@app.post("/index_data")
async def index_local_data(txt_filepath: str, images_dir: str, chat_name: str = "Imported Chat"):
    """
    Reads a local WhatsApp .txt file and a directory of images,
    then parses and indexes them.
    """
    if not os.path.exists(txt_filepath) or not os.path.exists(images_dir):
        raise HTTPException(status_code=400, detail="Paths do not exist.")
        
    metadata_list = parse_whatsapp_chat(txt_filepath, chat_name)
    indexed_count = 0
    
    for meta in metadata_list:
        image_path = os.path.join(images_dir, meta['filename'])
        if os.path.exists(image_path):
            vector = embedder.embed_image(image_path)
            if vector is not None:
                success = indexer.add_record(meta, vector)
                if success:
                    indexed_count += 1
                    
    indexer.save_index()
    return {"message": f"Successfully indexed {indexed_count} images out of {len(metadata_list)} found in chat log."}

@app.post("/search")
async def search_image(file: UploadFile = File(...)):
    """
    Accepts an uploaded image, generates a vector, and searches the index.
    """
    # Save the uploaded file temporarily
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # Embed the query image
        query_vector = embedder.embed_image(temp_path)
        if query_vector is None:
             raise HTTPException(status_code=500, detail="Failed to process image.")
             
        # Search the index
        results = indexer.search(query_vector, top_k=5)
        return {"results": results}
        
    finally:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/upload_archive")
async def upload_archive(
    files: List[UploadFile] = File(...),
    chat_name: str = Form(...),
    sender_name: str = Form(...)
):
    indexed_count = 0
    pattern = re.compile(r'WhatsApp Image (\d{4}-\d{2}-\d{2}) at (\d{1,2}\.\d{2}\.\d{2}\s+[APM]{2})', re.IGNORECASE)
    
    for file in files:
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        try:
            date_str = "Unknown Date"
            time_str = "Unknown Time"
            
            match = pattern.search(file.filename)
            if match:
                date_str = match.group(1)
                time_str = match.group(2).replace('.', ':')
                
            meta = {
                "filename": file.filename,
                "sender": sender_name,
                "date": date_str,
                "time": time_str,
                "chat_name": chat_name
            }
            
            vector = embedder.embed_image(temp_path)
            if vector is not None:
                success = indexer.add_record(meta, vector)
                if success:
                    indexed_count += 1
                    # Upload to Supabase Storage
                    with open(temp_path, 'rb') as f:
                        try:
                            indexer.supabase.storage.from_("whatsapp-images").upload(
                                path=file.filename,
                                file=f,
                                file_options={"content-type": file.content_type}
                            )
                        except Exception as e:
                            print(f"Storage upload error: {e}")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
    indexer.save_index()
    return {"message": f"Successfully indexed {indexed_count} out of {len(files)} images."}

@app.get("/api/gallery")
async def get_gallery_data():
    """
    Returns the 50 most recent images from the Supabase index.
    """
    try:
        recent_images = indexer.get_recent_images(limit=50)
        return {"total_count": len(recent_images), "images": recent_images} # Note: Real total count requires a count query, simplifying for now
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sync_message")
async def sync_message(
    file: UploadFile = File(...),
    chat_name: str = Form(...),
    sender_name: str = Form(...),
    date: str = Form(...),
    time: str = Form(...)
):
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        meta = {
            "filename": file.filename,
            "sender": sender_name,
            "date": date,
            "time": time,
            "chat_name": chat_name
        }
        
        vector = embedder.embed_image(temp_path)
        if vector is not None:
            success = indexer.add_record(meta, vector)
            if success:
                indexer.save_index()
                # Upload to Supabase Storage
                with open(temp_path, 'rb') as f:
                    try:
                        indexer.supabase.storage.from_("whatsapp-images").upload(
                            path=file.filename,
                            file=f,
                            file_options={"content-type": file.content_type}
                        )
                    except Exception as e:
                        print(f"Storage upload error: {e}")
                return {"message": "Image synced successfully"}
            else:
                return {"message": "Image already exists in index"}
        else:
            raise HTTPException(status_code=500, detail="Failed to embed image.")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

