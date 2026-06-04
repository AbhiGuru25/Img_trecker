const { Client, LocalAuth } = require('whatsapp-web.js');
const axios = require('axios');
const FormData = require('form-data');
const qrcode = require('qrcode');
const express = require('express');
const cors = require('cors');

// State variables for the web UI
let currentQR = null;
let currentStatus = 'INITIALIZING'; // States: INITIALIZING, NEEDS_SCAN, AUTHENTICATED, CONNECTED, DISCONNECTED

// Setup Express API
const app = express();
app.use(cors());

app.get('/api/status', (req, res) => {
    res.json({
        status: currentStatus,
        qr: currentQR
    });
});

app.listen(8001, () => {
    console.log('WhatsApp Status API running on port 8001. Waiting for web requests...');
});

// Setup WhatsApp Client
console.log("Starting WhatsApp Auto-Sync Daemon (Live Mode)...");

const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: {
        headless: true,
        args: ['--no-sandbox']
    }
});

client.on('qr', async (qr) => {
    console.log("QR Code requested! Serving it to the Web API...");
    currentStatus = 'NEEDS_SCAN';
    try {
        // Generate a base64 image of the QR code so the browser can render it
        currentQR = await qrcode.toDataURL(qr, { margin: 1, width: 300 });
    } catch (err) {
        console.error("Failed to generate QR image:", err);
    }
});

client.on('authenticated', () => {
    console.log("Authenticated successfully!");
    currentStatus = 'AUTHENTICATED';
    currentQR = null; // Hide the QR code from the UI
});

client.on('ready', () => {
    console.log('Client is ready and listening to incoming messages!');
    currentStatus = 'CONNECTED';
});

client.on('disconnected', (reason) => {
    console.log('Client disconnected:', reason);
    currentStatus = 'DISCONNECTED';
});

client.on('message', async msg => {
    if (msg.hasMedia) {
        const chat = await msg.getChat();
        const contact = await msg.getContact();
        
        const chatName = chat.name || "Private Chat";
        const senderName = contact.pushname || contact.number || "Unknown Sender";
        const timestamp = new Date(msg.timestamp * 1000);
        
        console.log(`\nNew media received from ${senderName} in group ${chatName}`);
        
        try {
            const media = await msg.downloadMedia();
            if (media && (media.mimetype.includes('image/jpeg') || media.mimetype.includes('image/png'))) {
                console.log("Downloading and syncing image...");
                
                const extension = media.mimetype.split('/')[1];
                const dateStr = timestamp.toISOString().split('T')[0];
                const timeStr = timestamp.toTimeString().split(' ')[0].replace(/:/g, '.'); 
                
                const uniqueId = msg.id.id; 
                const filename = `WhatsApp Image ${dateStr} at ${timeStr}_${uniqueId}.${extension}`;
                
                const form = new FormData();
                form.append('chat_name', chatName);
                form.append('sender_name', senderName);
                form.append('date', dateStr);
                form.append('time', timestamp.toTimeString().split(' ')[0]);
                
                const buffer = Buffer.from(media.data, 'base64');
                form.append('file', buffer, filename);
                
                const response = await axios.post('http://127.0.0.1:8000/api/sync_message', form, {
                    headers: { ...form.getHeaders() }
                });
                
                console.log(`Success: ${response.data.message}`);
            }
        } catch (error) {
            console.error("Error downloading or syncing media:", error.message);
        }
    }
});

client.initialize();
