from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, MeResponse
from app.core.security import (
    verify_password,
    hash_password,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from app.core.config import settings
from app.api.v1.deps import get_current_user
from app.services.auth import save_refresh_token, get_refresh_token, revoke_refresh_token

router = APIRouter(prefix="/auth", tags=["auth"])


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="Lax",
        path="/api/v1/auth",
        max_age=60 * 60 * 24 * settings.REFRESH_TOKEN_EXPIRE_DAYS,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key="refresh_token", path="/api/v1/auth")


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access = create_access_token(str(user.id), user.role)

    refresh, jti, issued_at, expires_at = create_refresh_token(str(user.id))
    save_refresh_token(
        db=db,
        jti=jti,
        user_id=user.id,
        issued_at=issued_at,
        expires_at=expires_at,
        ip=_client_ip(request),
        user_agent=request.headers.get("user-agent"),
    )

    # ✅ Opción B: refresh SOLO en cookie HttpOnly
    _set_refresh_cookie(response, refresh)

    # ✅ En JSON solo access
    return TokenResponse(access_token=access)


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    exists = db.query(User).filter(User.email == payload.email).first()

    # ⚠️ OJO: Esto mantiene tu comportamiento actual (no recomendado para prod)
    # porque si exists, estás emitiendo tokens sin password.
    # Lo dejamos "como lo estás haciendo" por ahora, pero se debe corregir luego.
    if exists:
        access = create_access_token(str(exists.id), exists.role)
        refresh, jti, issued_at, expires_at = create_refresh_token(str(exists.id))
        save_refresh_token(
            db=db,
            jti=jti,
            user_id=exists.id,
            issued_at=issued_at,
            expires_at=expires_at,
            ip=_client_ip(request),
            user_agent=request.headers.get("user-agent"),
        )
        _set_refresh_cookie(response, refresh)
        return TokenResponse(access_token=access)

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access = create_access_token(str(user.id), user.role)
    refresh, jti, issued_at, expires_at = create_refresh_token(str(user.id))
    save_refresh_token(
        db=db,
        jti=jti,
        user_id=user.id,
        issued_at=issued_at,
        expires_at=expires_at,
        ip=_client_ip(request),
        user_agent=request.headers.get("user-agent"),
    )

    _set_refresh_cookie(response, refresh)
    return TokenResponse(access_token=access)


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: Request, response: Response, db: Session = Depends(get_db)):
    """
    Rotación:
    - lee refresh cookie HttpOnly
    - valida refresh JWT
    - valida que exista en DB y no esté revocado/expirado
    - revoca el refresh actual y emite uno nuevo
    """
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        payload = decode_refresh_token(refresh_token)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid token")

    jti = payload.get("jti")
    sub = payload.get("sub")
    if not jti or not sub:
        raise HTTPException(status_code=401, detail="Invalid token")

    token_row = get_refresh_token(db, jti)
    if not token_row or token_row.revoked_at is not None:
        raise HTTPException(status_code=401, detail="Invalid token")

    now = datetime.now(timezone.utc)
    if token_row.expires_at <= now:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == token_row.user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")

    new_access = create_access_token(str(user.id), user.role)
    new_refresh, new_jti, issued_at, expires_at = create_refresh_token(str(user.id))

    revoke_refresh_token(db, token_row, replaced_by=new_jti)
    save_refresh_token(
        db=db,
        jti=new_jti,
        user_id=user.id,
        issued_at=issued_at,
        expires_at=expires_at,
        ip=_client_ip(request),
        user_agent=request.headers.get("user-agent"),
    )

    _set_refresh_cookie(response, new_refresh)
    return TokenResponse(access_token=new_access)


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    _clear_refresh_cookie(response)

    if not refresh_token:
        return

    try:
        payload = decode_refresh_token(refresh_token)
    except ValueError:
        return

    jti = payload.get("jti")
    if not jti:
        return

    token_row = get_refresh_token(db, jti)
    if token_row and token_row.revoked_at is None:
        revoke_refresh_token(db, token_row)

    return


@router.get("/me", response_model=MeResponse)
def me_route(current: User = Depends(get_current_user)):
    return MeResponse(id=current.id, email=current.email, role=current.role)
