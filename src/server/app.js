const express = require('express');
const http = require('http');
const socketIo = require('socket.io');
const path = require('path');
const cors = require('cors');
const helmet = require('helmet');

const diagramRoutes = require('./routes/diagrams');
const userRoutes = require('./routes/users');
const { initDatabase } = require('./database/init');

const app = express();
const server = http.createServer(app);
const io = socketIo(server, {
  cors: {
    origin: "*",
    methods: ["GET", "POST"]
  }
});

// Middleware
app.use(helmet());
app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(express.static(path.join(__dirname, '../../public')));

// Routes
app.use('/api/diagrams', diagramRoutes);
app.use('/api/users', userRoutes);

// Serve main page
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, '../../public/index.html'));
});

// Socket.io for real-time collaboration
io.on('connection', (socket) => {
  console.log('User connected:', socket.id);
  
  socket.on('join-diagram', (diagramId) => {
    socket.join(diagramId);
    console.log(`User ${socket.id} joined diagram ${diagramId}`);
  });
  
  socket.on('diagram-update', (data) => {
    socket.to(data.diagramId).emit('diagram-update', data);
  });
  
  socket.on('cursor-move', (data) => {
    socket.to(data.diagramId).emit('cursor-move', data);
  });
  
  socket.on('disconnect', () => {
    console.log('User disconnected:', socket.id);
  });
});

// Initialize database and start server
const PORT = process.env.PORT || 3000;

initDatabase().then(() => {
  server.listen(PORT, () => {
    console.log(`Diagram Management System running on port ${PORT}`);
  });
}).catch(err => {
  console.error('Failed to initialize database:', err);
  process.exit(1);
});