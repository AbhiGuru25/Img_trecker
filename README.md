# WhatsApp Image Finder - Setup Guide

This folder contains the complete source code for the WhatsApp Image Finder and the Auto-Sync Daemon. 

To run this on a completely new PC, follow these steps exactly:

## Prerequisites
1. **Install Python**: Download and install Python 3.10+ from `python.org`. (Make sure to check the box "Add Python to PATH" during installation).
2. **Install Node.js**: Download and install Node.js from `nodejs.org`.

## Step 1: Start the Python Search Server
1. Open a terminal (Command Prompt or PowerShell) inside this folder.
2. Create a virtual environment by running:
   ```cmd
   python -m venv venv
   ```
3. Activate the virtual environment:
   ```cmd
   .\venv\Scripts\Activate.ps1
   ```
   *(If it says scripts are disabled, run: `Set-ExecutionPolicy Unrestricted -Scope CurrentUser` and try again).*
4. Install the required Python libraries:
   ```cmd
   pip install -r requirements.txt
   ```
5. Start the backend server:
   ```cmd
   uvicorn src.app:app --host 127.0.0.1 --port 8000
   ```
6. Open your web browser and go to `http://127.0.0.1:8000`. You should see the web interface! Leave this terminal open.

## Step 2: Start the WhatsApp Auto-Sync Daemon
1. Open a **second** new terminal window.
2. Navigate into the `sync_daemon` folder:
   ```cmd
   cd sync_daemon
   ```
3. Install the required Node.js libraries:
   ```cmd
   npm install
   ```
4. Start the listener script:
   ```cmd
   node index.js
   ```
5. Scan the QR code that appears in the terminal using your phone's WhatsApp "Linked Devices" feature.

## You're done!
The Node script is now silently downloading images and sending them to the Python server, which saves them and makes them searchable in your web browser. 

*Note: If you ever want to link a different phone, delete the `.wwebjs_auth` folder inside `sync_daemon` to force a new QR code.*
