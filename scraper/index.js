/**
 * index.js — Edoofa WhatsApp Voice Note Scraper
 *
 * Connects to WhatsApp via whatsapp-web.js, listens to monitored groups,
 * and automatically downloads voice notes into per-student folders with
 * structured filenames:  YYYY-MM-DD_NN_senderType.ogg
 *
 * Usage:
 *   npm start              — live listening mode
 *   npm run backfill       — fetch recent history then exit
 */

const fs = require('fs');
const path = require('path');
const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const config = require('./config');

// ── Contacts ────────────────────────────────────────────────────────────────
let contacts = { team_members: [], students: {} };
try {
  contacts = JSON.parse(fs.readFileSync(config.CONTACTS_PATH, 'utf-8'));
  console.log(`📒 Loaded contacts: ${contacts.team_members.length} team members, ${Object.keys(contacts.students).length} students`);
} catch (err) {
  console.warn('⚠️  Could not load contacts.json – all senders will be classified as "parent".');
}

// ── Backfill flag ───────────────────────────────────────────────────────────
const BACKFILL = process.argv.includes('--backfill');
if (BACKFILL) console.log('🔄 Running in BACKFILL mode');

// ── WhatsApp Client ─────────────────────────────────────────────────────────
const client = new Client({
  authStrategy: new LocalAuth(),
  puppeteer: { headless: true },
});

// ─────────────────────────────────────────────────────────────────────────────
//  Helper Functions
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Check whether a group name matches any keyword in TARGET_GROUPS.
 * Comparison is case-insensitive.
 */
function isMonitoredGroup(name) {
  if (!name) return false;
  const lower = name.toLowerCase();
  return config.TARGET_GROUPS.some((kw) => lower.includes(kw.toLowerCase()));
}

/**
 * Extract student name from the group name by stripping the TARGET_GROUPS
 * keyword and common separators (' - ', ' | ', ': ').
 * Spaces are replaced with underscores.
 *   e.g. 'Edoofa - John Doe' → 'John_Doe'
 */
function extractStudentName(groupName) {
  let name = groupName;

  // Remove each TARGET_GROUPS keyword (case-insensitive)
  for (const kw of config.TARGET_GROUPS) {
    const regex = new RegExp(kw.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi');
    name = name.replace(regex, '');
  }

  // Strip common separators
  name = name.replace(/\s*[-|:]+\s*/g, ' ').trim();

  // Replace remaining spaces with underscores
  return name.replace(/\s+/g, '_') || 'Unknown';
}

/**
 * Classify the sender by checking their phone against contacts.json.
 *   - Matches team_members → 'edoofa_mentor'
 *   - Matches students[groupName] → 'student'
 *   - Otherwise → 'parent'
 */
function classifySender(phone, groupName) {
  const clean = sanitizePhone(phone);

  // Check team members
  if (contacts.team_members.some((m) => sanitizePhone(m.phone) === clean)) {
    return 'edoofa_mentor';
  }

  // Check student entry for this group
  const studentEntry = contacts.students[groupName];
  if (studentEntry && sanitizePhone(studentEntry.phone) === clean) {
    return 'student';
  }

  return 'parent';
}

/**
 * Strip the @c.us / @s.whatsapp.net suffix and any non-digit characters.
 */
function sanitizePhone(phone) {
  if (!phone) return '';
  return phone.replace(/@.*$/, '').replace(/\D/g, '');
}

/**
 * Convert a Unix epoch timestamp (seconds) to a YYYY-MM-DD string.
 */
function formatDate(timestamp) {
  const d = new Date(timestamp * 1000);
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  return `${yyyy}-${mm}-${dd}`;
}

/**
 * Count existing files in studentDir that start with the given date prefix
 * and return the next sequence number (1-indexed).
 */
function getNextSequence(studentDir, date) {
  if (!fs.existsSync(studentDir)) return 1;

  const existing = fs.readdirSync(studentDir).filter((f) => f.startsWith(date));
  return existing.length + 1;
}

// ─────────────────────────────────────────────────────────────────────────────
//  Core: download & save a single voice note
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Download a voice note message and persist it to disk.
 * @param {object} msg        - whatsapp-web.js Message object (type 'ptt')
 * @param {string} groupName  - full WhatsApp group name
 * @param {boolean} skipExisting - if true, skip when file already exists (backfill)
 */
async function saveVoiceNote(msg, groupName, skipExisting = false) {
  try {
    const studentName = extractStudentName(groupName);
    const senderPhone = msg.author || msg.from;
    const senderType = classifySender(senderPhone, groupName);
    const date = formatDate(msg.timestamp);

    const studentDir = path.join(config.VOICE_NOTES_DIR, studentName);
    fs.mkdirSync(studentDir, { recursive: true });

    const seq = getNextSequence(studentDir, date);
    const filename = `${date}_${seq.toString().padStart(2, '0')}_${senderType}.ogg`;
    const filepath = path.join(studentDir, filename);

    // In backfill mode, skip files that already exist
    if (skipExisting && fs.existsSync(filepath)) {
      console.log(`⏭️  Skipped (exists): ${studentName}/${filename}`);
      return;
    }

    // Download voice note media
    const media = await msg.downloadMedia();
    if (!media || !media.data) {
      console.error(`❌ Failed to download media for message in ${groupName}`);
      return;
    }

    // Write the .ogg file
    fs.writeFileSync(filepath, Buffer.from(media.data, 'base64'));
    console.log(`📥 Saved: ${studentName}/${filename}`);
  } catch (err) {
    console.error(`❌ Error saving voice note from ${groupName}:`, err.message);
  }
}

// ─────────────────────────────────────────────────────────────────────────────
//  Events
// ─────────────────────────────────────────────────────────────────────────────

// Display QR code for first-time authentication
client.on('qr', (qr) => {
  console.log('\n📱 Scan this QR code with WhatsApp to log in:\n');
  qrcode.generate(qr, { small: true });
});

// Session authenticated (cached credentials)
client.on('authenticated', () => {
  console.log('🔐 Session authenticated');
});

// Authentication failure
client.on('auth_failure', (err) => {
  console.error('🚫 Authentication failed:', err);
  process.exit(1);
});

// Disconnected — attempt reconnect
client.on('disconnected', (reason) => {
  console.warn('⚠️  Disconnected:', reason, '— attempting to reconnect…');
  client.initialize().catch((err) => {
    console.error('❌ Reconnect failed:', err.message);
  });
});

// ── Ready ───────────────────────────────────────────────────────────────────
client.on('ready', async () => {
  console.log('✅ WhatsApp connected! Listening for voice notes...');
  console.log(`   Monitoring groups matching: [${config.TARGET_GROUPS.join(', ')}]`);
  console.log(`   Saving to: ${config.VOICE_NOTES_DIR}\n`);

  // ── Backfill mode ──────────────────────────────────────────────────────
  if (BACKFILL) {
    console.log('🔄 Starting backfill — fetching recent messages from monitored groups…\n');
    try {
      const chats = await client.getChats();
      const groups = chats.filter((c) => c.isGroup && isMonitoredGroup(c.name));

      console.log(`   Found ${groups.length} monitored group(s)\n`);

      for (const group of groups) {
        console.log(`📂 Processing group: ${group.name}`);
        const messages = await group.fetchMessages({ limit: 200 });
        const voiceNotes = messages.filter((m) => m.type === 'ptt');
        console.log(`   ${voiceNotes.length} voice note(s) found`);

        for (const msg of voiceNotes) {
          await saveVoiceNote(msg, group.name, /* skipExisting */ true);
        }
      }

      console.log('\n✅ Backfill complete');
      process.exit(0);
    } catch (err) {
      console.error('❌ Backfill failed:', err.message);
      process.exit(1);
    }
  }
});

// ── Live message listener ───────────────────────────────────────────────────
client.on('message', async (msg) => {
  try {
    // Only process voice notes (PTT = push-to-talk)
    if (msg.type !== 'ptt') return;

    const chat = await msg.getChat();

    // Only process group messages
    if (!chat.isGroup) return;

    // Only process monitored groups
    if (!isMonitoredGroup(chat.name)) return;

    console.log(`🎤 Voice note received in: ${chat.name}`);
    await saveVoiceNote(msg, chat.name);
  } catch (err) {
    console.error('❌ Error processing message:', err.message);
  }
});

// ── Start ───────────────────────────────────────────────────────────────────
console.log('🚀 Edoofa WhatsApp Voice Note Scraper');
console.log('   Initializing…\n');
client.initialize();
