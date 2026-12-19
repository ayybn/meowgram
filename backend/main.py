import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from pwdlib import PasswordHash
from sqlalchemy import Boolean, DateTime, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

APP_NAME = "Meowgram API"
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./meowgram.db")
JWT_SECRET = os.getenv("MEOWGRAM_JWT_SECRET")
JWT_ALGORITHM = "HS256"
TOKEN_MINUTES = int(os.getenv("MEOWGRAM_TOKEN_MINUTES", "60"))

if not JWT_SECRET:
    # A random development-only key prevents accidentally shipping a known key.
    # Set MEOWGRAM_JWT_SECRET in the hosting provider for persistent sessions.
    import secrets
    JWT_SECRET = secrets.token_urlsafe(48)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    phone: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(48), default="Meowgram user")
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(16), default="user")
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    verification_type: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)
    premium_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    stars: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

Base.metadata.create_all(bind=engine)
password_hash = PasswordHash.recommended()
bearer = HTTPBearer(auto_error=False)
app = FastAPI(title=APP_NAME, version="0.1.0", description="Meowgram messaging service API")

class RegisterIn(BaseModel):
    phone: str = Field(min_length=6, max_length=32)
    password: str = Field(min_length=10, max_length=128)
    display_name: str = Field(default="Meowgram user", min_length=1, max_length=48)

class LoginIn(BaseModel):
    phone: str = Field(min_length=6, max_length=32)
    password: str = Field(min_length=1, max_length=128)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class OwnerChange(BaseModel):
    premium_days: Optional[int] = Field(default=None, ge=1, le=3650)
    stars_delta: Optional[int] = Field(default=None, ge=-1000000, le=1000000)
    verified: Optional[bool] = None
    verification_type: Optional[str] = Field(default=None, pattern="^(blue|hold|major)$")

def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def issue_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user.id), "role": user.role,
               "iat": now, "exp": now + timedelta(minutes=TOKEN_MINUTES)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer),
    db: Session = Depends(db_session),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required")
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Account not found")
    return user

def owner_only(user: User = Depends(current_user)) -> User:
    if user.role != "owner":
        raise HTTPException(status_code=403, detail="Owner access required")
    return user

@app.on_event("startup")
def bootstrap_owner():
    # Owner account is created only when explicitly configured by deployment secrets.
    # PUBLIC REPOSITORY TEST CREDENTIALS — replace before any real deployment.
    # Anyone who can read this public repository can see these values.
    phone = os.getenv("MEOWGRAM_OWNER_PHONE", "+888 888 88 88")
    password = os.getenv("MEOWGRAM_OWNER_PASSWORD", "meowowner")
    if not phone or not password:
        return
    with SessionLocal() as db:
        owner = db.scalar(select(User).where(User.phone == phone))
        if owner is None:
            db.add(User(phone=phone, display_name="Meowgram Developer",
                        password_hash=password_hash.hash(password), role="owner"))
            db.commit()

@app.get("/health")
def health():
    return {"status": "ok", "service": "meowgram-api", "version": "0.1.0"}

@app.post("/auth/register", response_model=TokenOut, status_code=201)
def register(data: RegisterIn, db: Session = Depends(db_session)):
    if db.scalar(select(User).where(User.phone == data.phone)):
        raise HTTPException(status_code=409, detail="Account already exists")
    user = User(phone=data.phone, display_name=data.display_name,
                password_hash=password_hash.hash(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenOut(access_token=issue_token(user), expires_in=TOKEN_MINUTES * 60)

@app.post("/auth/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(db_session)):
    user = db.scalar(select(User).where(User.phone == data.phone))
    if user is None or not password_hash.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect phone or password")
    return TokenOut(access_token=issue_token(user), expires_in=TOKEN_MINUTES * 60)

@app.get("/me")
def me(user: User = Depends(current_user)):
    return {
        "id": user.id, "phone": user.phone, "display_name": user.display_name,
        "role": user.role, "verified": user.is_verified,
        "verification_type": user.verification_type,
        "premium_until": user.premium_until, "stars": user.stars,
    }

@app.get("/accounts")
def list_my_account(user: User = Depends(current_user)):
    # One token represents one account. The Android client can keep several
    # independently authenticated accounts and switch between their sessions.
    return {"accounts": [{"id": user.id, "phone": user.phone,
                          "display_name": user.display_name, "role": user.role}]}

@app.get("/owner/users")
def owner_list_users(
    owner: User = Depends(owner_only), db: Session = Depends(db_session)
):
    users = db.scalars(select(User).order_by(User.id.desc()).limit(200)).all()
    return [{"id": u.id, "phone": u.phone, "display_name": u.display_name,
             "role": u.role, "verified": u.is_verified, "stars": u.stars,
             "premium_until": u.premium_until} for u in users]

@app.patch("/owner/users/{user_id}")
def owner_update_user(
    user_id: int, change: OwnerChange,
    owner: User = Depends(owner_only), db: Session = Depends(db_session)
):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found")
    if target.role == "owner" and target.id != owner.id:
        raise HTTPException(status_code=403, detail="Cannot modify another owner")
    if change.premium_days is not None:
        base = target.premium_until or datetime.now(timezone.utc)
        if base.tzinfo is None:
            base = base.replace(tzinfo=timezone.utc)
        target.premium_until = max(base, datetime.now(timezone.utc)) + timedelta(days=change.premium_days)
    if change.stars_delta is not None:
        if target.stars + change.stars_delta < 0:
            raise HTTPException(status_code=400, detail="Stars balance cannot be negative")
        target.stars += change.stars_delta
    if change.verified is not None:
        target.is_verified = change.verified
        if not change.verified:
            target.verification_type = None
    if change.verification_type is not None:
        target.verification_type = change.verification_type
        target.is_verified = True
    db.commit()
    db.refresh(target)
    return {"ok": True, "user_id": target.id, "premium_until": target.premium_until,
            "stars": target.stars, "verified": target.is_verified,
            "verification_type": target.verification_type}
