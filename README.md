# RAG Insurance System

A Retrieval-Augmented Generation system for insurance agents to query company documents using natural language.

## Architecture

- **Frontend**: React.js chat interface
- **Backend**: Flask API with JWT authentication
- **Database**: PostgreSQL with pgvector extension
- **LLM**: LLaMA-3 via Ollama
- **Deployment**: Docker containers

## Quick Start

1. Start services:2. Access the application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000/api
   - Database: localhost:5432

## Development Status

- [x] Basic project structure
- [x] Database schema with pgvector
- [x] Authentication endpoints
- [ ] RAG pipeline implementation
- [ ] Frontend chat interface
- [ ] Document ingestion
- [ ] LLM integration

## Next Steps

The next phase will implement the RAG pipeline and document processing services.
