import os
import sys
import hashlib
import secrets

# Add backend directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from backend.app.core.database import Base, engine, SessionLocal
from backend.app.models.schemas import User, Project

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    hash_bytes = hashlib.pbkdf2_hmac(
        'sha256', 
        password.encode('utf-8'), 
        salt.encode('utf-8'), 
        100000
    )
    return f"{salt}:{hash_bytes.hex()}"

def init_db():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if project seeds exist
        project = db.query(Project).filter(Project.id == 1).first()
        if not project:
            print("Seeding default project...")
            new_project = Project(
                id=1,
                name="Living E-Commerce App",
                root_path="src/client-app",
                description="Simulated client e-commerce application dynamically analyzed and evolved by the platform."
            )
            db.add(new_project)
            
        # Check if admin user seeds exist
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            print("Seeding admin user...")
            new_admin = User(
                username="admin",
                email="admin@livingsoftware.org",
                hashed_password=hash_password("admin123"),
                is_active=True
            )
            db.add(new_admin)
            
        db.commit()
        print("Database initialization successful!")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
