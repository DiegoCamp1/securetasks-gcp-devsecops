from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import hash_password

USER_EMAIL = "user1@securetasks.dev"
USER_PASSWORD = "User12345!"

def main():
    if SessionLocal is None:
        raise RuntimeError("DATABASE_URL not configured")
    db: Session = SessionLocal()
    try:
        exists = db.query(User).filter(User.email == USER_EMAIL).first()
        if exists:
            print("User already exists:", USER_EMAIL)
            return
        user = User(
            email=USER_EMAIL,
            password_hash=hash_password(USER_PASSWORD),
            role="user",
        )
        db.add(user)
        db.commit()
        print("User created:", USER_EMAIL)
        print("Password:", USER_PASSWORD)
    finally:
        db.close()

if __name__ == "__main__":
    main()
