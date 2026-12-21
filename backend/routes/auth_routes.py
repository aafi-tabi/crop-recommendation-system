from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from db.database import get_db
from services.auth_service import register_user, login_user
from services.token_service import create_token

router = APIRouter()


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/register")
def register(data: RegisterRequest, db=Depends(get_db)):
    try:
        user = register_user(db, data.name, data.email, data.password)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


@router.post("/login")
def login(data: LoginRequest, db=Depends(get_db)):
    try:
        user = login_user(db, data.email, data.password)
    except ValueError as error:
        raise HTTPException(status_code=401, detail=str(error))
    return {"access_token": create_token(user), "token_type": "bearer", "role": user.role}