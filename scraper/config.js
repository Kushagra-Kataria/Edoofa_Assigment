/**
 * config.js — Configuration loader for the Edoofa WhatsApp Scraper.
 *
 * Reads environment variables from the project-root .env file (one level up)
 * and exports typed, defaulted settings consumed by index.js.
 */

const path = require('path');
const dotenv = require('dotenv');

// Load .env from the parent directory (d:\Edoofa\.env)
dotenv.config({ path: path.resolve(__dirname, '../.env') });

module.exports = {
  /**
   * Directory where downloaded voice notes are stored.
   * Each student gets a sub-folder named after the extracted student name.
   * Default: ../voice_notes  (relative to scraper/)
   */
  VOICE_NOTES_DIR: process.env.VOICE_NOTES_DIR || path.resolve(__dirname, '../voice_notes'),

  /**
   * Keywords used to identify monitored WhatsApp groups.
   * A group is monitored if its name contains ANY of these keywords (case-insensitive).
   * Provide a comma-separated list in the env var, e.g. "Edoofa,Mentor".
   * Default: ['Edoofa']
   */
  TARGET_GROUPS: process.env.TARGET_GROUPS
    ? process.env.TARGET_GROUPS.split(',').map((s) => s.trim())
    : ['Edoofa'],

  /**
   * Path to the contacts.json file that maps phone numbers to roles.
   * Default: ./contacts.json  (inside scraper/)
   */
  CONTACTS_PATH: process.env.CONTACTS_PATH || path.resolve(__dirname, './contacts.json'),
};
