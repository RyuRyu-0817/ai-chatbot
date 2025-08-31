# app/schemas.py
from __future__ import annotations
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

# ---------- User ----------
class UserBase(BaseModel):
    nickname: str = Field(..., min_length=1, max_length=10)
    role: str = "member"

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserRead(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True  # ormからpydanticの変換を許可

# ---------- ログイン系 --------
class TokenRequest(BaseModel):
    nickname: str = Field(..., min_length=1, max_length=10)
    password: str = Field(..., min_length=6)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"    