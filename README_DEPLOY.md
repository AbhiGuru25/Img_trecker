# How to Deploy Your AI Search Engine to the Cloud (Render.com)

Now that your Desktop App is handling the WhatsApp connection locally, you can put your Web UI and AI Search Engine on the public internet so you can access it from your phone!

### Step 1: Push your code to GitHub
1. Create a free account at [GitHub](https://github.com/).
2. Create a new, **Private** repository called `whatsapp-tracker-backend`.
3. Upload the following files from your `d:\Img_trecker` folder to the repository:
   - `src/` (folder)
   - `static/` (folder)
   - `requirements.txt`

*(Note: Do NOT upload the `.env` file, the `data/` folder, or the `sync_daemon/` folder)*

### Step 2: Deploy to Render
1. Create a free account at [Render](https://render.com/).
2. Click **New +** and select **Web Service**.
3. Connect your GitHub account and select your `whatsapp-tracker-backend` repository.
4. Set the following settings:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn src.app:app --host 0.0.0.0 --port $PORT`
   - **Instance Type:** Free
5. Scroll down to **Environment Variables** and add your Supabase Keys:
   - Key: `SUPABASE_URL` | Value: *(Your Supabase URL)*
   - Key: `SUPABASE_KEY` | Value: *(Your Supabase Anon Key)*
6. Click **Create Web Service**.

### Step 3: Link your Desktop App
Once Render finishes building your site, it will give you a public URL (e.g., `https://img-trecker.onrender.com`).
Currently, your Desktop App is pushing images to `http://127.0.0.1:8000/api/sync_message`. 

If you want your Desktop App to push to your new cloud website instead, open `sync_daemon/index.js`, find this line:
`const response = await axios.post('http://127.0.0.1:8000/api/sync_message', form ...)`
and replace `http://127.0.0.1:8000` with your new Render URL! Then, run the `.exe` installer again!
