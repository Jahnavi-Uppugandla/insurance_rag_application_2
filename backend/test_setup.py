import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User
from app.models.document import Document
from app.models.chat import ChatSession

def test_database_setup():
    """Test database connection and models"""
    app = create_app()
    
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            
            # Test user creation
            test_user = User(username='testuser', email='test@example.com')
            test_user.set_password('testpass')
            
            db.session.add(test_user)
            db.session.commit()
            
            print("✅ Database setup successful!")
            print(f"✅ Test user created with ID: {test_user.id}")
            
            # Clean up
            db.session.delete(test_user)
            db.session.commit()
            
        except Exception as e:
            print(f"❌ Database test failed: {str(e)}")
            return False
    
    return True

if __name__ == '__main__':
    test_database_setup()
