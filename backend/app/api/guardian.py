"""
监护人API路由
实现风险事件通知和远程干预
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.core.config import settings


router = APIRouter()


class GuardianBindRequest(BaseModel):
    """绑定监护人请求"""
    user_id: str = Field(..., description="用户ID")
    guardian_phone: str = Field(..., description="监护人手机号")
    guardian_name: Optional[str] = Field(None, description="监护人姓名")
    relation: str = Field(..., description="关系")


class NotificationRequest(BaseModel):
    """通知请求"""
    user_id: str
    detection_id: str
    risk_level: str
    risk_score: float
    fraud_type: Optional[str]
    summary: str


class GuardianResponse(BaseModel):
    """监护人响应"""
    code: int = 200
    message: str = "success"
    data: Any


@router.post("/guardian/bind", response_model=GuardianResponse)
async def bind_guardian(request: GuardianBindRequest):
    """
    绑定监护人
    """
    try:
        # 这里应该写入数据库
        # 模拟绑定成功
        return GuardianResponse(data={
            "user_id": request.user_id,
            "guardian_phone": request.guardian_phone,
            "guardian_name": request.guardian_name,
            "relation": request.relation,
            "status": "active",
            "bind_time": datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/guardian/notify")
async def notify_guardian(
    background_tasks: BackgroundTasks,
    request: NotificationRequest
):
    """
    通知监护人
    
    风险事件发生时通知监护人
    """
    try:
        # 检查是否达到通知阈值
        if request.risk_score < settings.RISK_THRESHOLD_MEDIUM:
            return {
                "code": 200,
                "message": "风险等级未达到通知阈值",
                "data": {"sent": False}
            }
        
        # 后台发送通知
        background_tasks.add_task(
            send_guardian_notification,
            request.user_id,
            request.dict()
        )
        
        return {
            "code": 200,
            "message": "通知已发送",
            "data": {
                "sent": True,
                "notification_id": f"notif_{datetime.utcnow().timestamp()}",
                "channels": ["sms", "app_push"]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def send_guardian_notification(user_id: str, notification_data: dict):
    """
    发送监护人通知（后台任务）
    """
    # 这里实现实际的通知发送逻辑
    # 如：短信、推送、微信等
    pass


@router.get("/guardian/{user_id}")
async def get_guardian_info(user_id: str):
    """
    获取监护人信息
    """
    # 模拟数据
    return GuardianResponse(data={
        "user_id": user_id,
        "guardians": [
            {
                "guardian_id": "g_001",
                "name": "父亲",
                "phone": "138****1234",
                "relation": "父亲",
                "status": "active",
                "notification_enabled": True
            }
        ],
        "notification_history": [
            {
                "id": "notif_001",
                "time": "2024-01-15 10:30:00",
                "type": "高风险预警",
                "status": "已处理",
                "response": "已联系用户确认"
            }
        ]
    })


@router.post("/guardian/intervention")
async def request_intervention(
    user_id: str,
    intervention_type: str,
    reason: str
):
    """
    请求监护人干预
    
    干预类型：
    - call: 电话联系
    - block: 临时冻结
    - verify: 转账验证
    """
    return GuardianResponse(data={
        "intervention_id": f"intv_{datetime.utcnow().timestamp()}",
        "user_id": user_id,
        "type": intervention_type,
        "status": "requested",
        "request_time": datetime.utcnow().isoformat()
    })


@router.get("/guardian/alerts/{user_id}")
async def get_guardian_alerts(
    user_id: str,
    status: Optional[str] = None,
    limit: int = 10
):
    """
    获取风险预警记录
    """
    alerts = [
        {
            "alert_id": "alert_001",
            "user_id": user_id,
            "time": "2024-01-15T10:30:00Z",
            "risk_level": "high",
            "fraud_type": "虚假贷款",
            "summary": "检测到用户访问可疑贷款网站",
            "status": "resolved",
            "guardian_action": "已电话提醒用户"
        },
        {
            "alert_id": "alert_002",
            "user_id": user_id,
            "time": "2024-01-10T14:20:00Z",
            "risk_level": "medium",
            "fraud_type": "冒充客服",
            "summary": "接到可疑退款电话",
            "status": "resolved",
            "guardian_action": "用户已挂断电话"
        }
    ]
    
    if status:
        alerts = [a for a in alerts if a["status"] == status]
    
    return GuardianResponse(data={
        "total": len(alerts),
        "alerts": alerts[:limit]
    })


@router.post("/guardian/emergency-block/{user_id}")
async def emergency_block(user_id: str, reason: str):
    """
    紧急冻结/阻断
    
    监护人远程触发紧急保护措施
    """
    return GuardianResponse(data={
        "action_id": f"block_{datetime.utcnow().timestamp()}",
        "user_id": user_id,
        "action": "emergency_block",
        "measures": [
            "暂停转账功能",
            "拦截可疑电话",
            "发送预警短信"
        ],
        "effective_until": "2024-01-16T10:30:00Z",
        "status": "active"
    })
