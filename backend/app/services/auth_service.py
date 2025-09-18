from flask_jwt_extended import create_access_token, decode_token
from app import db
from app.models.user import User
from datetime import timedelta
import logging

class AuthService:
    @staticmethod
    def authenticate_user(username: str, password: str):
        """Authenticate user and return user object if valid"""
        try:
            user = User.query.filter_by(username=username).first()
            
            if user and user.check_password(password):
                return user
            return None
        except Exception as e:
            logging.error(f"Authentication error: {str(e)}")
            return None
    
    @staticmethod
    def create_user(username: str, email: str, password: str):
        """Create new user account"""
        try:
            # Check if user already exists
            if User.query.filter_by(username=username).first():
                raise ValueError("Username already exists")
            
            if User.query.filter_by(email=email).first():
                raise ValueError("Email already exists")
            
            # Create new user
            user = User(username=username, email=email)
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            return user
        except Exception as e:
            db.session.rollback()
            logging.error(f"User creation error: {str(e)}")
            raise
    
    @staticmethod
    def generate_token(user_id: int):
        """Generate JWT access token for user"""
        try:
            access_token = create_access_token(
                identity=str(user_id),
                expires_delta=timedelta(hours=24)
            )
            return access_token
        except Exception as e:
            logging.error(f"Token generation error: {str(e)}")
            raise
    
    @staticmethod
    def get_user_by_id(user_id: int):
        """Get user by ID"""
        try:
            return User.query.get(user_id)
        except Exception as e:
            logging.error(f"User lookup error: {str(e)}")
            return None
