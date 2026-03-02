from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.core.security import verify_password
from sqlalchemy import select


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def save_refresh_token(
    db: Session,
    jti: str,
    user_id: int,
    issued_at: datetime,
    expires_at: datetime,
    ip: str | None = None,
    user_agent: str | None = None,
):
    token = RefreshToken(
        id=jti,
        user_id=user_id,
        issued_at=issued_at,
        expires_at=expires_at,
        ip=ip,
        user_agent=user_agent,
    )
    db.add(token)
    db.commit()
    return token


def get_refresh_token(db: Session, jti: str) -> RefreshToken | None:
    stmt = select(RefreshToken).where(RefreshToken.id == jti)
    return db.execute(stmt).scalar_one_or_none()


def revoke_refresh_token(
    db: Session,
    token: RefreshToken,
    replaced_by: str | None = None,
):
    token.revoked_at = datetime.now(timezone.utc)
    token.replaced_by = replaced_by
    db.commit()
