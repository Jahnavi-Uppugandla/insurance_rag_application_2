from app import create_app, db
from app.models.user import User
from app.models.document import Document, DocumentChunk
from app.models.chat import ChatSession
from app.models.message import Message

def init_database():
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created successfully!")
        
        # Check if tables exist
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"Created tables: {tables}")

if __name__ == '__main__':
    init_database()
