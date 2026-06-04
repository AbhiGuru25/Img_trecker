const { Client, LocalAuth } = require('whatsapp-web.js');
const axios = require('axios');
const FormData = require('form-data');

console.log("Starting WhatsApp Deep Historical Sync...");
console.log("This will crawl backward through your chats to download old images.");

const client = new Client({
    authStrategy: new LocalAuth(), // Uses the existing session so you don't have to scan QR again
    puppeteer: {
        headless: true,
        args: ['--no-sandbox']
    }
});

client.on('ready', async () => {
    console.log('\n✅ Client is ready! Fetching list of all chats...');
    
    try {
        const chats = await client.getChats();
        console.log(`Found ${chats.length} total chats/groups.`);
        
        let totalImagesSynced = 0;

        // Iterate through every chat
        for (let i = 0; i < chats.length; i++) {
            const chat = chats[i];
            console.log(`\n[Chat ${i+1}/${chats.length}] Analyzing: ${chat.name || "Unknown"}`);
            
            try {
                // Fetch the last 500 messages from this chat
                const messages = await chat.fetchMessages({limit: 500});
                console.log(`  Found ${messages.length} recent messages to scan...`);
                
                for (const msg of messages) {
                    if (msg.hasMedia) {
                        const contact = await msg.getContact();
                        const senderName = contact.pushname || contact.number || "Unknown Sender";
                        const timestamp = new Date(msg.timestamp * 1000);
                        
                        try {
                            const media = await msg.downloadMedia();
                            
                            if (media && (media.mimetype.includes('image/jpeg') || media.mimetype.includes('image/png'))) {
                                console.log(`  -> Downloading image sent by ${senderName} on ${timestamp.toISOString().split('T')[0]}`);
                                
                                const extension = media.mimetype.split('/')[1];
                                const dateStr = timestamp.toISOString().split('T')[0];
                                const timeStr = timestamp.toTimeString().split(' ')[0].replace(/:/g, '.'); 
                                
                                const uniqueId = msg.id.id; 
                                const filename = `WhatsApp Image ${dateStr} at ${timeStr}_${uniqueId}.${extension}`;
                                
                                const form = new FormData();
                                form.append('chat_name', chat.name || "Private Chat");
                                form.append('sender_name', senderName);
                                form.append('date', dateStr);
                                form.append('time', timestamp.toTimeString().split(' ')[0]);
                                
                                const buffer = Buffer.from(media.data, 'base64');
                                form.append('file', buffer, filename);
                                
                                // Send to Python Server
                                const response = await axios.post('http://127.0.0.1:8000/api/sync_message', form, {
                                    headers: { ...form.getHeaders() }
                                });
                                
                                totalImagesSynced++;
                            }
                        } catch (mediaError) {
                            console.error(`  [X] Failed to download media in ${chat.name}:`, mediaError.message);
                        }
                    }
                }
            } catch (chatError) {
                console.error(`  [X] Failed to fetch messages for ${chat.name}:`, chatError.message);
            }
        }
        
        console.log(`\n🎉 Deep Sync Complete! Total historical images synced: ${totalImagesSynced}`);
        console.log("You can safely close this script now.");
        process.exit(0);

    } catch (e) {
        console.error("Critical error during Deep Sync:", e);
        process.exit(1);
    }
});

client.initialize();
