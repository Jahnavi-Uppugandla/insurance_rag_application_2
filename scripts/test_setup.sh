#!/bin/bash
echo "Testing RAG Insurance System Setup..."
echo "1. Testing database connection..."
docker-compose exec postgres psql -U postgres -d rag_insurance -c "SELECT COUNT(*) FROM users;"
echo "2. Testing Ollama connection..."
curl -X POST http://localhost:11434/api/generate -d '{"model":"llama3","prompt":"Hello","stream":false}' || echo "Ollama test failed (expected - no model downloaded yet)"
echo "Setup test complete!"
