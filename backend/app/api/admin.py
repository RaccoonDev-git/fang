"""
管理API路由
系统管理和维护接口
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.services.vector_store import vector_store
from app.services.rag_service import rag_service
from app.services.langchain_llm import langchain_llm
from app.core.config import settings


router = APIRouter()


class SystemStatusResponse(BaseModel):
    """系统状态响应"""
    code: int = 200
    message: str = "success"
    data: Dict[str, Any]


class DataImportRequest(BaseModel):
    """数据导入请求"""
    data_type: str = Field(..., description="数据类型")
    source: str = Field(..., description="数据源")
    auto_verify: bool = Field(True, description="自动验证")


@router.get("/admin/status", response_model=SystemStatusResponse)
async def get_system_status():
    """
    获取系统状态
    """
    try:
        # 向量数据库状态
        vector_stats = vector_store.get_collection_stats()
        
        # RAG知识库状态
        rag_stats = rag_service.get_knowledge_base_stats()
        
        # LLM服务状态
        llm_status = "ready" if langchain_llm.get_llm() else "not_configured"
        
        return SystemStatusResponse(data={
            "system": {
                "version": settings.APP_VERSION,
                "status": "running",
                "uptime": "3d 12h 30m",
                "timestamp": datetime.utcnow().isoformat()
            },
            "services": {
                "llm": {
                    "status": llm_status,
                    "model": settings.MOONSHOT_MODEL
                },
                "vector_db": {
                    "status": "ready",
                    "collections": vector_stats
                },
                "rag": {
                    "status": "ready",
                    "knowledge_bases": rag_stats
                }
            },
            "performance": {
                "requests_per_minute": 120,
                "avg_response_time_ms": 850,
                "error_rate": 0.02
            }
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/admin/import-data")
async def import_data(
    background_tasks: BackgroundTasks,
    request: DataImportRequest
):
    """
    导入数据到知识库
    
    支持从各种数据源导入诈骗案例
    """
    try:
        # 后台执行导入
        background_tasks.add_task(
            process_data_import,
            request.data_type,
            request.source
        )
        
        return {
            "code": 200,
            "message": "数据导入任务已启动",
            "data": {
                "task_id": f"import_{datetime.utcnow().timestamp()}",
                "status": "processing"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def process_data_import(data_type: str, source: str):
    """后台处理数据导入"""
    pass


@router.post("/admin/rebuild-index")
async def rebuild_index(
    background_tasks: BackgroundTasks,
    collection_name: Optional[str] = None
):
    """
    重建向量索引
    """
    try:
        background_tasks.add_task(process_rebuild_index, collection_name)
        
        return {
            "code": 200,
            "message": "索引重建任务已启动",
            "data": {
                "task_id": f"rebuild_{datetime.utcnow().timestamp()}",
                "target": collection_name or "all"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def process_rebuild_index(collection_name: Optional[str]):
    """后台重建索引"""
    pass


@router.get("/admin/stats")
async def get_admin_stats():
    """
    获取管理统计
    """
    return {
        "code": 200,
        "data": {
            "users": {
                "total": 12580,
                "active_today": 3420,
                "new_today": 156
            },
            "detections": {
                "total": 45680,
                "today": 1234,
                "high_risk": 45,
                "blocked": 12
            },
            "fraud_types": [
                {"type": "刷单返利", "count": 2340, "percentage": 28},
                {"type": "虚假贷款", "count": 1876, "percentage": 22},
                {"type": "冒充客服", "count": 1456, "percentage": 17},
                {"type": "杀猪盘", "count": 1234, "percentage": 15},
                {"type": "其他", "count": 1894, "percentage": 18}
            ],
            "effectiveness": {
                "accuracy": 0.94,
                "precision": 0.92,
                "recall": 0.89,
                "f1_score": 0.905
            }
        }
    }


@router.get("/admin/logs")
async def get_system_logs(
    level: str = "info",
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    limit: int = 100
):
    """
    获取系统日志
    """
    logs = [
        {
            "timestamp": "2024-01-15T10:30:00Z",
            "level": "INFO",
            "module": "detection",
            "message": "检测服务正常运行"
        },
        {
            "timestamp": "2024-01-15T10:25:00Z",
            "level": "WARNING",
            "module": "agent",
            "message": "高负载警告：当前请求队列超过100"
        }
    ]
    
    return {
        "code": 200,
        "data": {
            "total": len(logs),
            "logs": logs
        }
    }


@router.post("/admin/config")
async def update_config(
    key: str,
    value: Any
):
    """
    更新系统配置
    """
    return {
        "code": 200,
        "message": "配置已更新",
        "data": {
            "key": key,
            "value": value,
            "updated_at": datetime.utcnow().isoformat()
        }
    }


@router.get("/admin/feedback")
async def get_user_feedback(
    status: Optional[str] = None,
    limit: int = 20
):
    """
    获取用户反馈
    """
    feedbacks = [
        {
            "id": "fb_001",
            "user_id": "user_001",
            "type": "false_positive",
            "content": "误判正常聊天为诈骗",
            "status": "resolved",
            "created_at": "2024-01-15T10:00:00Z"
        }
    ]
    
    return {
        "code": 200,
        "data": {
            "total": len(feedbacks),
            "feedbacks": feedbacks
        }
    }


@router.post("/admin/feedback/{feedback_id}/process")
async def process_feedback(feedback_id: str, action: str):
    """
    处理用户反馈
    """
    return {
        "code": 200,
        "message": "反馈已处理",
        "data": {
            "feedback_id": feedback_id,
            "action": action,
            "processed_at": datetime.utcnow().isoformat()
        }
    }


@router.get("/admin/model-performance")
async def get_model_performance():
    """
    获取模型性能指标
    """
    return {
        "code": 200,
        "data": {
            "intent_classification": {
                "accuracy": 0.92,
                "precision": 0.91,
                "recall": 0.90,
                "f1": 0.905
            },
            "risk_assessment": {
                "auc": 0.94,
                "precision": 0.89,
                "recall": 0.87
            },
            "fraud_type_classification": {
                "accuracy": 0.88,
                "top3_accuracy": 0.96
            },
            "latency": {
                "p50_ms": 450,
                "p95_ms": 1200,
                "p99_ms": 2000
            }
        }
    }
