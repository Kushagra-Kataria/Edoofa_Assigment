const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const axios = require('axios');

const WEBHOOK_URL = 'http://127.0.0.1:8000/webhook/voice-note';

// Initialize the client with local authentication to save the session
const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: {
        args: ['--no-sandbox', '--disable-setuid-sandbox'],
    }
});

// Event: QR Code generation
client.on('qr', (qr) => {
    console.log('\n[!] Scan the QR code below to log in:');
    qrcode.generate(qr, { small: true });
});

// Event: Client is ready
client.on('ready', () => {
    console.log('[✓] WhatsApp Client is ready and authenticated!');
    console.log('[*] Listening for incoming voice notes from groups...\n');
});

// Event: Message received
client.on('message', async (msg) => {
    try {
        // 1. Filter for voice notes
        if (msg.hasMedia && msg.type === 'ptt') {
            
            // 2. Only process messages from groups
            if (msg.from.endsWith('@g.us')) {
                console.log(`\n[+] Voice note detected! Message ID: ${msg.id._serialized}`);
                
                // Fetch group details
                let groupName = 'Unknown Group';
                try {
                    const chat = await msg.getChat();
                    groupName = chat.name || groupName;
                } catch (error) {
                    console.error('[-] Failed to fetch chat details:', error.message);
                }

                const metadata = {
                    groupId: msg.from,
                    groupName: groupName,
                    senderId: msg.author || msg.from, // author is available for group messages
                    timestamp: msg.timestamp
                };

                console.log('[*] Group:', metadata.groupName);
                console.log('[*] Sender:', metadata.senderId);
                console.log('[*] Downloading media...');

                // 3. Download the media
                const media = await msg.downloadMedia();
                
                if (!media) {
                    console.error('[-] Failed to download media.');
                    return;
                }

                console.log('[✓] Media downloaded successfully.');
                console.log(`[*] Forwarding to webhook: ${WEBHOOK_URL}...`);

                // 4. Send metadata and base64 media via POST request
                // Updated payload to match FastAPI perfectly
                const payload = {
                    groupId: metadata.groupId,
                    groupName: metadata.groupName,
                    senderId: metadata.senderId,
                    timestamp: metadata.timestamp,
                    duration: msg.duration || 0,
                    audioBase64: media.data
                };
            

                try {
                    const response = await axios.post(WEBHOOK_URL, payload);
                    console.log(`[✓] Webhook delivered successfully! Status: ${response.status}`);
                } catch (webhookError) {
                    console.error(`[-] Webhook delivery failed: ${webhookError.message}`);
                    if (webhookError.response) {
                        console.error('[-] Webhook response:', webhookError.response.data);
                    }
                }
            }
        }
    } catch (err) {
        console.error('[-] An unexpected error occurred while processing a message:', err);
    }
});

// Event: Authentication failure
client.on('auth_failure', msg => {
    console.error('[-] Authentication failure:', msg);
});

// Event: Disconnected
client.on('disconnected', (reason) => {
    console.log('[-] Client was disconnected:', reason);
});

// Start the client
console.log('[*] Starting WhatsApp client...');
client.initialize();
