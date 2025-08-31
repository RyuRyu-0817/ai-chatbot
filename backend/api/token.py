from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..db.deps import get_db
from ..db.models import User
from ..db.schemas import TokenRequest, TokenResponse
from ..settings import settings
import bcrypt
from datetime import timedelta, datetime
from jose import jwt


router = APIRouter()

@router.post("", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login(payload: TokenRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.nickname == payload.nickname).first()
    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(status_code=401, detail="Incorrect nickname or password")

    access_token = create_access_token(
        data={"sub": str(user.id)}        
    )

    return {"access_token": access_token, "token_type": "bearer"}

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)