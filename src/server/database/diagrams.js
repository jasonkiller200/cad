const { getDatabase } = require('./init');

function getDiagrams() {
    return new Promise((resolve, reject) => {
        const db = getDatabase();
        const sql = 'SELECT * FROM diagrams ORDER BY updated_at DESC';
        
        db.all(sql, [], (err, rows) => {
            if (err) {
                reject(err);
                return;
            }
            
            const diagrams = rows.map(row => ({
                id: row.id,
                title: row.title,
                shapes: row.shapes ? JSON.parse(row.shapes) : [],
                createdAt: row.created_at,
                updatedAt: row.updated_at
            }));
            
            resolve(diagrams);
        });
    });
}

function getDiagram(id) {
    return new Promise((resolve, reject) => {
        const db = getDatabase();
        const sql = 'SELECT * FROM diagrams WHERE id = ?';
        
        db.get(sql, [id], (err, row) => {
            if (err) {
                reject(err);
                return;
            }
            
            if (!row) {
                resolve(null);
                return;
            }
            
            const diagram = {
                id: row.id,
                title: row.title,
                shapes: row.shapes ? JSON.parse(row.shapes) : [],
                createdAt: row.created_at,
                updatedAt: row.updated_at
            };
            
            resolve(diagram);
        });
    });
}

function createDiagram(diagramData) {
    return new Promise((resolve, reject) => {
        const db = getDatabase();
        const sql = `
            INSERT INTO diagrams (id, title, shapes, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        `;
        
        const params = [
            diagramData.id,
            diagramData.title,
            JSON.stringify(diagramData.shapes),
            diagramData.createdAt,
            diagramData.updatedAt
        ];
        
        db.run(sql, params, function(err) {
            if (err) {
                reject(err);
                return;
            }
            
            resolve({ id: diagramData.id, changes: this.changes });
        });
    });
}

function updateDiagram(diagramData) {
    return new Promise((resolve, reject) => {
        const db = getDatabase();
        const sql = `
            UPDATE diagrams 
            SET title = ?, shapes = ?, updated_at = ?
            WHERE id = ?
        `;
        
        const params = [
            diagramData.title,
            JSON.stringify(diagramData.shapes),
            diagramData.updatedAt,
            diagramData.id
        ];
        
        db.run(sql, params, function(err) {
            if (err) {
                reject(err);
                return;
            }
            
            if (this.changes === 0) {
                reject(new Error('Diagram not found'));
                return;
            }
            
            resolve({ id: diagramData.id, changes: this.changes });
        });
    });
}

function deleteDiagram(id) {
    return new Promise((resolve, reject) => {
        const db = getDatabase();
        const sql = 'DELETE FROM diagrams WHERE id = ?';
        
        db.run(sql, [id], function(err) {
            if (err) {
                reject(err);
                return;
            }
            
            if (this.changes === 0) {
                reject(new Error('Diagram not found'));
                return;
            }
            
            resolve({ id, changes: this.changes });
        });
    });
}

function searchDiagrams(query) {
    return new Promise((resolve, reject) => {
        const db = getDatabase();
        const sql = `
            SELECT * FROM diagrams 
            WHERE title LIKE ? 
            ORDER BY updated_at DESC
        `;
        
        db.all(sql, [`%${query}%`], (err, rows) => {
            if (err) {
                reject(err);
                return;
            }
            
            const diagrams = rows.map(row => ({
                id: row.id,
                title: row.title,
                shapes: row.shapes ? JSON.parse(row.shapes) : [],
                createdAt: row.created_at,
                updatedAt: row.updated_at
            }));
            
            resolve(diagrams);
        });
    });
}

module.exports = {
    getDiagrams,
    getDiagram,
    createDiagram,
    updateDiagram,
    deleteDiagram,
    searchDiagrams
};