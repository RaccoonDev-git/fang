"""
系统配置模块
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List, Optional
import os


class Settings(BaseSettings):
    """应用配置类"""
    
    # 基础配置
    APP_NAME: str = "多模态反诈智能体系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # API配置
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AntiFraud AI System"
    
    # CORS配置
    BACKEND_CORS_ORIGINS: List[str] = ["*"]
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./antifraud.db"
    ASYNC_DATABASE_URL: str = "sqlite+aiosqlite:///./antifraud.db"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 阿里云通义千问 API配置 (兼容OpenAI接口)
    MOONSHOT_API_KEY: str = ""
    MOONSHOT_API_BASE: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    MOONSHOT_MODEL: str = "qwen-plus"
    
    # OpenAI兼容配置
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_API_BASE: Optional[str] = None
    
    # 向量数据库配置
    VECTOR_DB_PATH: str = "./vector_db"
    EMBEDDING_MODEL: str = "BAAI/bge-large-zh-v1.5"
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 50
    TOP_K: int = 5
    
    # 安全配置
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天
    
    # 文件上传配置
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    ALLOWED_AUDIO_TYPES: List[str] = ["audio/wav", "audio/mp3", "audio/m4a", "audio/webm"]
    
    # 反诈业务配置
    # 风险等级阈值
    RISK_THRESHOLD_LOW: float = 0.3
    RISK_THRESHOLD_MEDIUM: float = 0.6
    RISK_THRESHOLD_HIGH: float = 0.85
    
    # 预警配置
    WARNING_COOLDOWN_MINUTES: int = 30
    MAX_DAILY_WARNINGS: int = 20
    
    # 监护人配置
    GUARDIAN_NOTIFICATION_ENABLED: bool = True
    EMERGENCY_CONTACT_COOLDOWN: int = 5  # 分钟
    
    # 多模态处理配置
    OCR_ENABLED: bool = True
    ASR_ENABLED: bool = True
    FACE_DETECTION_ENABLED: bool = False
    
    # 性能配置
    WORKER_THREADS: int = 4
    REQUEST_TIMEOUT: int = 30
    
    # 自适应进化配置
    AUTO_LEARNING_ENABLED: bool = True
    CASE_REVIEW_THRESHOLD: int = 100
    FEEDBACK_WEIGHT: float = 0.3
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


# 全局配置对象
settings = get_settings()
