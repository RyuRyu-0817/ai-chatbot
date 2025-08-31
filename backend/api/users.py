from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from ..db.deps import get_db
from ..db.models import User
from ..db.schemas import UserCreate, UserRead
import bcrypt

router = APIRouter()

"""
Userの作成
Payload: リクエストボディ(JSON)をUserCreateスキーマでバリデーショ済みのオブジェクト
"""
@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):    
    someone = db.query(User).filter(User.nickname == payload.nickname).first()
    if someone:
        raise HTTPException(status_code=409, detail="nickname already exists")
        
    user = User(
        nickname=payload.nickname,
        password=hash_password(payload.password),
        role=payload.role,
    )

    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=500, detail="DB error while creating user")
    
    db.refresh(user)

    return user

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")