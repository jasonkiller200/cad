const express = require('express');
const { v4: uuidv4 } = require('uuid');
const { getDiagrams, getDiagram, createDiagram, updateDiagram, deleteDiagram } = require('../database/diagrams');

const router = express.Router();

// GET /api/diagrams - Get all diagrams
router.get('/', async (req, res) => {
    try {
        const diagrams = await getDiagrams();
        res.json(diagrams);
    } catch (error) {
        console.error('Error fetching diagrams:', error);
        res.status(500).json({ error: 'Failed to fetch diagrams' });
    }
});

// GET /api/diagrams/:id - Get a specific diagram
router.get('/:id', async (req, res) => {
    try {
        const diagram = await getDiagram(req.params.id);
        if (!diagram) {
            return res.status(404).json({ error: 'Diagram not found' });
        }
        res.json(diagram);
    } catch (error) {
        console.error('Error fetching diagram:', error);
        res.status(500).json({ error: 'Failed to fetch diagram' });
    }
});

// POST /api/diagrams - Create a new diagram
router.post('/', async (req, res) => {
    try {
        const { title, shapes } = req.body;
        
        if (!title) {
            return res.status(400).json({ error: 'Title is required' });
        }
        
        const diagramId = uuidv4();
        const diagramData = {
            id: diagramId,
            title,
            shapes: shapes || [],
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString()
        };
        
        await createDiagram(diagramData);
        res.status(201).json(diagramData);
    } catch (error) {
        console.error('Error creating diagram:', error);
        res.status(500).json({ error: 'Failed to create diagram' });
    }
});

// PUT /api/diagrams - Update an existing diagram
router.put('/', async (req, res) => {
    try {
        const { id, title, shapes } = req.body;
        
        if (!id) {
            return res.status(400).json({ error: 'Diagram ID is required' });
        }
        
        const existingDiagram = await getDiagram(id);
        if (!existingDiagram) {
            return res.status(404).json({ error: 'Diagram not found' });
        }
        
        const updatedData = {
            id,
            title: title || existingDiagram.title,
            shapes: shapes || existingDiagram.shapes,
            createdAt: existingDiagram.createdAt,
            updatedAt: new Date().toISOString()
        };
        
        await updateDiagram(updatedData);
        res.json(updatedData);
    } catch (error) {
        console.error('Error updating diagram:', error);
        res.status(500).json({ error: 'Failed to update diagram' });
    }
});

// DELETE /api/diagrams/:id - Delete a diagram
router.delete('/:id', async (req, res) => {
    try {
        const diagram = await getDiagram(req.params.id);
        if (!diagram) {
            return res.status(404).json({ error: 'Diagram not found' });
        }
        
        await deleteDiagram(req.params.id);
        res.json({ message: 'Diagram deleted successfully' });
    } catch (error) {
        console.error('Error deleting diagram:', error);
        res.status(500).json({ error: 'Failed to delete diagram' });
    }
});

module.exports = router;