from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

engine = None
SessionLocal = None

if settings.DATABASE_URL:
    engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    if SessionLocal is None:
        # 503 = servicio no listo (DB no configurada)
        raise HTTPException(
            status_code=503,
            detail="DB not configured. Set DATABASE_URL in .env (based on .env.example).",
        )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
