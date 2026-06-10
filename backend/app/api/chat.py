"""
Chat API - Stable Version
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from app.services.enhanced_agent import enhanced_agent

router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    has_image: bool = False


@router.post("/chat")
async def chat(request: ChatRequest):
    """Chat with AI assistant"""
    try:
        response = await enhanced_agent.chat_response(
            message=request.message,
            has_image=request.has_image
        )
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "response": response,
                "type": "chat"
            }
        }
    except Exception as e:
        # Return fallback response on error
        return {
            "code": 200,
            "message": "success",
            "data": {
                "response": "抱歉，服务暂时不可用。您可以：\n1. 使用「风险检测」功能分析可疑内容\n2. 拨打反诈专线 96110 咨询\n3. 遇到紧急情况请拨打 110",
                "type": "fallback"
            }
        }


@router.get("/chat/quick-replies")
async def get_quick_replies():
    """Get quick reply options"""
    return {
        "code": 200,
        "data": [
            {"text": "What is Pig Butchering scam?", "icon": "🐷"},
            {"text": "How to identify fake customer service?", "icon": "👤"},
            {"text": "What to do if scammed?", "icon": "🚨"},
            {"text": "Elderly fraud prevention", "icon": "👴"},
            {"text": "Student common scams", "icon": "🎓"}
        ]
    }
