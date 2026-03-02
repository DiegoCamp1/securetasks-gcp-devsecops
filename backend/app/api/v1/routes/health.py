from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    """
    Liveness probe.
    Indica que el proceso está vivo.
    """
    return {
        "status": "ok",
        "service": "securetasks-api",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/ready")
def ready(db: Session = Depends(get_db)):
    """
    Readiness probe.
    Verifica que la DB esté accesible.
    """
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "ready",
            "database": "ok",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    except Exception:
        # No exponemos error interno
        raise HTTPException(
            status_code=503,
            detail="Service not ready"
        )
