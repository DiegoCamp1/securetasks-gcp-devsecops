from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import hash_password

ADMIN_EMAIL = "admin@securetasks.dev"
ADMIN_PASSWORD = "Admin12345!"

def main():
    if SessionLocal is None:
        raise RuntimeError("DATABASE_URL not configured")
    db: Session = SessionLocal()
    try:
        exists = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if exists:
            print("Admin already exists:", ADMIN_EMAIL)
            return
        user = User(
            email=ADMIN_EMAIL,
            password_hash=hash_password(ADMIN_PASSWORD),
            role="admin",
        )
        db.add(user)
        db.commit()
        print("Admin created:", ADMIN_EMAIL)
        print("Password:", ADMIN_PASSWORD)
    finally:
        db.close()

if __name__ == "__main__":
    main()
