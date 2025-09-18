from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.chat import ChatSession
from app.models.message import Message
from app.models.document import DocumentChunk
from app.services.document_service import DocumentService
from app.services.rag_service import OllamaService
import logging

search_bp = Blueprint('search', __name__)
document_service = DocumentService()
ollama_service = OllamaService()

@search_bp.route('/debug', methods=['GET'])
@jwt_required()
def debug():
    """Debug endpoint to check database contents"""
    try:
        chunk_count = DocumentChunk.query.count()
        chunks_sample = DocumentChunk.query.limit(3).all()
        
        debug_info = {
            'total_chunks': chunk_count,
            'sample_chunks': [
                {
                    'id': chunk.id,
                    'document_id': chunk.document_id,
                    'filename': chunk.document.filename if chunk.document else 'Unknown',
                    'text_preview': chunk.chunk_text[:100] + '...',
                    'has_embedding': bool(chunk.embedding)
                }
                for chunk in chunks_sample
            ]
        }
        
        return jsonify(debug_info), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@search_bp.route('/query', methods=['POST'])
@jwt_required()
def query():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    query_text = data.get('query')
    session_id = data.get('session_id')
    
    if not query_text:
        return jsonify({'error': 'Query text required'}), 400
    
    try:
        # Get or create chat session
        if session_id:
            session = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
            if not session:
                return jsonify({'error': 'Session not found'}), 404
        else:
            session = ChatSession(user_id=user_id, title=query_text[:50] + '...')
            db.session.add(session)
            db.session.commit()
        
        # Check query limit
        query_count = len(session.messages) // 2
        if query_count >= 30:
            return jsonify({'error': 'Query limit reached. Please start a new session.'}), 429
        
        # Debug: Check how many chunks we have
        chunk_count = DocumentChunk.query.count()
        logging.info(f"Total chunks in database: {chunk_count}")
        
        if chunk_count == 0:
            response_text = "No documents have been uploaded yet. Please upload some insurance documents first."
            sources = []
        else:
            # Try search with fallback method for now (more reliable)
            try:
                search_results = document_service.search_documents_fallback(query_text, top_k=3)
                logging.info(f"Search returned {len(search_results)} results")
            except Exception as search_error:
                logging.error(f"Search failed: {str(search_error)}")
                search_results = []
            
            # Build context from search results
            context = ""
            sources = []
            for result in search_results:
                context += f"{result['chunk_text']}\n\n"
                sources.append({
                    'document_id': result['document_id'],
                    'chunk_id': result['chunk_id'],
                    'similarity_score': result['similarity_score'],
                    'filename': result['filename']
                })
            
            # Generate response using LLM
            if context.strip():
                logging.info(f"Sending context to LLM (length: {len(context)})")
                response_text = ollama_service.generate_response(query_text, context)
            else:
                response_text = "I found documents but couldn't extract relevant information. Please try rephrasing your question."
        
        # Save messages
        try:
            user_message = Message(
                session_id=session.id,
                message_type='user',
                content=query_text
            )
            assistant_message = Message(
                session_id=session.id,
                message_type='assistant',
                content=response_text,
                source_documents=sources
            )
            
            db.session.add(user_message)
            db.session.add(assistant_message)
            db.session.commit()
            
        except Exception as db_error:
            logging.error(f"Database error: {str(db_error)}")
            db.session.rollback()
        
        return jsonify({
            'answer': response_text,
            'sources': sources,
            'session_id': session.id,
            'debug': {
                'chunk_count': chunk_count,
                'search_results_count': len(search_results) if 'search_results' in locals() else 0,
                'context_length': len(context) if 'context' in locals() else 0
            }
        }), 200
        
    except Exception as e:
        try:
            db.session.rollback()
        except:
            pass
        logging.error(f"Query error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@search_bp.route('/ingest', methods=['POST'])
@jwt_required()
def ingest():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not document_service.allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    try:
        document = document_service.ingest_document(file, file.filename)
        return jsonify({
            'message': 'Document ingested successfully',
            'document': document.to_dict()
        }), 200
    except Exception as e:
        logging.error(f"Ingestion error: {str(e)}")
        return jsonify({'error': 'Failed to ingest document'}), 500

@search_bp.route('/sessions', methods=['GET'])
@jwt_required()
def get_sessions():
    user_id = get_jwt_identity()
    sessions = ChatSession.query.filter_by(user_id=user_id).order_by(ChatSession.created_at.desc()).all()
    return jsonify([session.to_dict() for session in sessions]), 200

@search_bp.route('/sessions/<int:session_id>/messages', methods=['GET'])
@jwt_required()
def get_messages(session_id):
    user_id = get_jwt_identity() 
    session = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    messages = Message.query.filter_by(session_id=session_id).order_by(Message.created_at).all()
    return jsonify([message.to_dict() for message in messages]), 200
