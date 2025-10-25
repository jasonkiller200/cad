const sqlite3 = require('sqlite3').verbose();
const path = require('path');

const DB_PATH = path.join(__dirname, '../../../database/diagrams.db');

let db = null;

function initDatabase() {
    return new Promise((resolve, reject) => {
        // Create database directory if it doesn't exist
        const fs = require('fs');
        const dbDir = path.dirname(DB_PATH);
        if (!fs.existsSync(dbDir)) {
            fs.mkdirSync(dbDir, { recursive: true });
        }
        
        db = new sqlite3.Database(DB_PATH, (err) => {
            if (err) {
                console.error('Error opening database:', err);
                reject(err);
                return;
            }
            
            console.log('Connected to SQLite database');
            
            // Create tables
            createTables()
                .then(() => {
                    console.log('Database tables created/verified');
                    resolve();
                })
                .catch(reject);
        });
    });
}

function createTables() {
    return new Promise((resolve, reject) => {
        const createDiagramsTable = `
            CREATE TABLE IF NOT EXISTS diagrams (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                shapes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        `;
        
        const createUsersTable = `
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        `;
        
        const createDiagramSharesTable = `
            CREATE TABLE IF NOT EXISTS diagram_shares (
                id TEXT PRIMARY KEY,
                diagram_id TEXT NOT NULL,
                user_id TEXT,
                share_token TEXT UNIQUE,
                permissions TEXT DEFAULT 'view',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (diagram_id) REFERENCES diagrams (id) ON DELETE CASCADE
            )
        `;
        
        db.serialize(() => {
            db.run(createDiagramsTable, (err) => {
                if (err) {
                    reject(err);
                    return;
                }
            });
            
            db.run(createUsersTable, (err) => {
                if (err) {
                    reject(err);
                    return;
                }
            });
            
            db.run(createDiagramSharesTable, (err) => {
                if (err) {
                    reject(err);
                    return;
                }
                resolve();
            });
        });
    });
}

function getDatabase() {
    if (!db) {
        throw new Error('Database not initialized. Call initDatabase() first.');
    }
    return db;
}

function closeDatabase() {
    return new Promise((resolve, reject) => {
        if (db) {
            db.close((err) => {
                if (err) {
                    reject(err);
                } else {
                    console.log('Database connection closed');
                    db = null;
                    resolve();
                }
            });
        } else {
            resolve();
        }
    });
}

module.exports = {
    initDatabase,
    getDatabase,
    closeDatabase
};