"""
报告API路由
生成安全监测报告
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from app.services.langchain_llm import langchain_llm


router = APIRouter()


class ReportRequest(BaseModel):
    """报告请求"""
    user_id: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    report_type: str = "weekly"  # daily, weekly, monthly


class ReportResponse(BaseModel):
    """报告响应"""
    code: int = 200
    message: str = "success"
    data: Any


@router.post("/report/generate", response_model=ReportResponse)
async def generate_report(request: ReportRequest):
    """
    生成安全监测报告
    
    基于LangChain生成可视化报告
    """
    try:
        # 计算日期范围
        end_date = datetime.utcnow()
        if request.report_type == "daily":
            start_date = end_date - timedelta(days=1)
        elif request.report_type == "weekly":
            start_date = end_date - timedelta(weeks=1)
        else:  # monthly
            start_date = end_date - timedelta(days=30)
        
        # 获取检测数据（模拟）
        detection_data = {
            "total_scans": 45,
            "high_risk": 2,
            "medium_risk": 5,
            "low_risk": 8,
            "safe": 30,
            "fraud_types": [
                {"type": "刷单返利", "count": 2},
                {"type": "虚假贷款", "count": 1}
            ]
        }
        
        # 生成报告摘要
        summary = await generate_report_summary(detection_data)
        
        # 构建报告
        report = {
            "report_id": f"rpt_{datetime.utcnow().timestamp()}",
            "user_id": request.user_id,
            "report_type": request.report_type,
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat()
            },
            "summary": summary,
            "statistics": detection_data,
            "risk_trend": [
                {"date": (start_date + timedelta(days=i)).strftime("%m-%d"), 
                 "risk_score": 0.3 + (i % 5) * 0.1}
                for i in range(7)
            ],
            "detailed_findings": [
                {
                    "date": "2024-01-15",
                    "type": "虚假贷款",
                    "risk_level": "high",
                    "description": "检测到用户访问可疑贷款网站",
                    "action_taken": "已拦截并警告"
                },
                {
                    "date": "2024-01-12",
                    "type": "刷单返利",
                    "risk_level": "high",
                    "description": "检测到用户添加可疑刷单群",
                    "action_taken": "已警告并通知监护人"
                }
            ],
            "recommendations": [
                "保持警惕，不要轻信陌生来电",
                "任何要求转账的情况都要核实",
                "建议安装国家反诈中心APP"
            ],
            "generated_at": datetime.utcnow().isoformat()
        }
        
        return ReportResponse(data=report)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def generate_report_summary(data: dict) -> str:
    """生成报告摘要"""
    prompt = f"""基于以下检测数据，生成一段简洁的安全报告摘要：

检测统计：
- 总检测次数：{data['total_scans']}
- 高风险次数：{data['high_risk']}
- 中风险次数：{data['medium_risk']}
- 低风险次数：{data['low_risk']}
- 安全次数：{data['safe']}

检测到的诈骗类型：
{chr(10).join([f"- {t['type']}: {t['count']}次" for t in data['fraud_types']])}

请生成100字以内的摘要，说明整体安全状况。"""

    try:
        response = await langchain_llm.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="你是安全分析师。"
        )
        return response
    except:
        return "报告期内检测到多次风险事件，建议提高警惕，加强防范。"


@router.get("/report/{user_id}/history")
async def get_report_history(user_id: str, limit: int = 10):
    """
    获取历史报告
    """
    reports = [
        {
            "report_id": "rpt_001",
            "type": "weekly",
            "period": "2024-01-08 至 2024-01-14",
            "risk_score": 0.35,
            "status": "completed",
            "created_at": "2024-01-15T00:00:00Z"
        },
        {
            "report_id": "rpt_002",
            "type": "weekly",
            "period": "2024-01-01 至 2024-01-07",
            "risk_score": 0.28,
            "status": "completed",
            "created_at": "2024-01-08T00:00:00Z"
        }
    ]
    
    return ReportResponse(data={
        "total": len(reports),
        "reports": reports[:limit]
    })


@router.get("/report/{report_id}")
async def get_report_detail(report_id: str):
    """
    获取报告详情
    """
    # 模拟报告详情
    return ReportResponse(data={
        "report_id": report_id,
        "title": "安全监测周报",
        "content": {
            "sections": [
                {
                    "title": "执行摘要",
                    "content": "本周系统运行正常，共检测到2次高风险事件，均已处理。"
                },
                {
                    "title": "风险分析",
                    "content": "主要风险来自虚假贷款和刷单返利类诈骗。"
                },
                {
                    "title": "防护建议",
                    "content": "建议加强对此类诈骗的识别和防范。"
                }
            ]
        }
    })


@router.post("/report/feedback")
async def submit_report_feedback(
    report_id: str,
    feedback: str,
    rating: int
):
    """
    提交报告反馈
    """
    return ReportResponse(data={
        "feedback_id": f"fb_{datetime.utcnow().timestamp()}",
        "report_id": report_id,
        "status": "received",
        "message": "感谢您的反馈"
    })


@router.get("/report/{user_id}/export")
async def export_report(user_id: str, report_id: str, format: str = "pdf"):
    """
    导出报告
    
    支持格式：pdf, html, json
    """
    return ReportResponse(data={
        "export_id": f"exp_{datetime.utcnow().timestamp()}",
        "report_id": report_id,
        "format": format,
        "download_url": f"/reports/{report_id}.{format}",
        "expires_at": (datetime.utcnow() + timedelta(hours=24)).isoformat()
    })
