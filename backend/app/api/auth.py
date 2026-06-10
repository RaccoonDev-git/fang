"""
Auth API - Stable Version
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class LoginRequest(BaseModel):
    phone: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user: dict


@router.post("/auth/login")
async def login(req: LoginRequest):
    """Mock login - returns demo user"""
    return {
        "code": 200,
        "data": {
            "token": "demo_token_12345",
            "user": {
                "id": "1",
                "phone": req.phone,
                "nickname": "Demo User",
                "type": "general"
            }
        }
    }


@router.post("/auth/register")
async def register(req: LoginRequest):
    """Mock register"""
    return {
        "code": 200,
        "message": "Registration successful",
        "data": {"user_id": "1"}
    }


@router.get("/auth/profile")
async def profile():
    """Get current user profile"""
    return {
        "code": 200,
        "data": {
            "id": "1",
            "phone": "138****8888",
            "nickname": "Demo User",
            "type": "general"
        }
    }
