# GenClip Web Interface

A modern web interface for GenClip with AI-powered presentation generation, project management, and file uploads.

## Features

### 🌐 **Web Interface**
- **Modern UI**: Built with FastAPI, Jinja2, and Tailwind CSS
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Real-time Updates**: Alpine.js for interactive components

### 👤 **User Management**
- **Authentication**: Secure login/register system
- **Session Management**: Persistent user sessions
- **Project Organization**: Personal project workspaces

### 📁 **Project Management**
- **Create Projects**: Organize presentations by project
- **File Uploads**: Upload resources for AI context
- **Version History**: Track generated presentations
- **Resource Management**: Manage uploaded files

### 🤖 **AI Integration**
- **Background Generation**: Non-blocking AI presentation creation
- **RAG Support**: Uses uploaded files for context
- **Progress Tracking**: Real-time generation status
- **Download Ready**: Direct PPTX download

## Quick Start

### 1. **Start Development Environment**
```bash
# Make startup script executable
chmod +x start-dev.sh

# Start all services
./start-dev.sh
```

### 2. **Configure Environment**
```bash
# Edit .env file with your Azure AI credentials
nano .env
```

### 3. **Start Web Application**
```bash
# Start the web server
poetry run genclip-web

# Or with auto-reload for development
uvicorn genclip.web.app:app --reload --host 0.0.0.0 --port 8000
```

### 4. **Access Web Interface**
Open your browser to: **http://localhost:8000**

## Architecture

### **Technology Stack**
- **Backend**: FastAPI (async Python web framework)
- **Frontend**: Jinja2 templates + Tailwind CSS + Alpine.js
- **Database**: PostgreSQL (user data, projects, resources)
- **Cache**: Redis (sessions, temporary data)
- **Vector DB**: Qdrant (RAG embeddings)
- **File Storage**: Local filesystem + optional MinIO

### **Services**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Browser   │    │   FastAPI App   │    │   PostgreSQL    │
│   (Frontend)    │◄──►│   (Backend)     │◄──►│   (User Data)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                       ┌────────┼────────┐
                       │                 │
              ┌─────────────────┐ ┌─────────────────┐
              │     Redis       │ │     Qdrant      │
              │   (Sessions)    │ │   (Vector DB)   │
              └─────────────────┘ └─────────────────┘
```

## Usage Workflow

### **1. User Registration/Login**
- Create account or sign in
- Secure session management
- Personal workspace access

### **2. Create Project**
- Name your presentation project
- Add description and AI prompt
- Set project parameters

### **3. Upload Resources**
- Drag & drop files
- Support for: PDF, DOC, TXT, images, presentations
- Files processed for RAG context

### **4. Generate Presentation**
- Click "Generate AI Presentation"
- Background processing with status updates
- Download ready PPTX when complete

### **5. Manage Results**
- View all generated presentations
- Download PPTX files
- Track generation history

## API Endpoints

### **Authentication**
- `GET /auth/login` - Login page
- `POST /auth/login` - Process login
- `GET /auth/register` - Registration page
- `POST /auth/register` - Process registration
- `POST /auth/logout` - Logout

### **Projects**
- `GET /projects` - List user projects
- `GET /projects/new` - New project form
- `POST /projects/new` - Create project
- `GET /projects/{id}` - Project detail
- `POST /projects/{id}/update` - Update project
- `POST /projects/{id}/delete` - Delete project

### **File Uploads**
- `POST /uploads/{project_id}` - Upload file
- `DELETE /uploads/{project_id}/{resource_id}` - Delete file

### **AI Generation**
- `POST /api/generate` - Start AI generation
- `GET /api/status/{presentation_id}` - Check status
- `GET /api/download/{presentation_id}` - Download PPTX

## Development

### **Project Structure**
```
src/genclip/web/
├── app.py              # FastAPI application
├── config.py           # Configuration settings
├── database.py         # Database models
├── models.py           # Pydantic models
├── routes/             # API routes
│   ├── auth.py         # Authentication
│   ├── projects.py     # Project management
│   ├── uploads.py      # File uploads
│   └── api.py          # AI generation API
└── templates/          # Jinja2 templates
    ├── base.html       # Base template
    ├── index.html      # Home page
    ├── auth/           # Auth templates
    └── projects/       # Project templates
```

### **Database Schema**
- **users**: User accounts and authentication
- **projects**: Project information and settings
- **resources**: Uploaded files and metadata
- **presentations**: Generated presentations and results

### **Environment Variables**
```env
# Web App
SECRET_KEY=your-secret-key
DEBUG=true

# Database
DATABASE_URL=postgresql+asyncpg://genclip:genclip_password@localhost:5432/genclip
REDIS_URL=redis://localhost:6379/0

# Vector Database
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Azure AI
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT=gpt-4
```

## Docker Setup

### **Development (Databases Only)**
```bash
# Start databases
docker-compose -f docker-compose.dev.yml up -d

# Stop databases
docker-compose -f docker-compose.dev.yml down
```

### **Production (Full Stack)**
```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down
```

## Troubleshooting

### **Common Issues**

1. **Port Already in Use**
   ```bash
   # Check what's using port 8000
   lsof -i :8000
   
   # Kill process if needed
   kill -9 <PID>
   ```

2. **Database Connection Failed**
   ```bash
   # Check if PostgreSQL is running
   docker-compose -f docker-compose.dev.yml ps
   
   # Restart if needed
   docker-compose -f docker-compose.dev.yml restart postgres
   ```

3. **File Upload Failed**
   ```bash
   # Check upload directory permissions
   ls -la uploads/
   
   # Create if missing
   mkdir -p uploads output
   chmod 755 uploads output
   ```

4. **AI Generation Failed**
   - Check Azure AI credentials in `.env`
   - Verify network connectivity
   - Check logs for specific errors

### **Logs and Debugging**
```bash
# View web app logs
poetry run genclip-web

# View database logs
docker-compose -f docker-compose.dev.yml logs postgres

# View all service logs
docker-compose -f docker-compose.dev.yml logs
```

## Security Notes

### **Production Deployment**
- Change `SECRET_KEY` to a strong random value
- Set `DEBUG=false`
- Use HTTPS with proper SSL certificates
- Configure firewall rules
- Use environment variables for secrets
- Regular security updates

### **File Upload Security**
- File type validation
- Size limits (50MB default)
- Virus scanning (recommended)
- Sandboxed processing

## Performance Tips

### **Database Optimization**
- Regular VACUUM and ANALYZE
- Monitor connection pool usage
- Index optimization for queries

### **File Storage**
- Use MinIO or cloud storage for production
- Implement file cleanup policies
- Consider CDN for static assets

### **Caching**
- Redis for session storage
- Application-level caching
- Database query optimization

## Support

- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs
- **Database Admin**: Use pgAdmin or similar tools
- **Vector DB UI**: http://localhost:6333/dashboard
- **File Storage UI**: http://localhost:9001 (MinIO)
