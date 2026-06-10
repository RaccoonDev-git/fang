"""
文件上传API路由
支持图片、音频等多媒体文件
"""
import os
import uuid
import shutil
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from pydantic import BaseModel
import aiofiles

from app.core.config import settings
from app.services.multimodal_processor import multimodal_processor


router = APIRouter()


class UploadResponse(BaseModel):
    """上传响应"""
    code: int = 200
    message: str = "success"
    data: dict


def get_file_extension(filename: str) -> str:
    """获取文件扩展名"""
    return os.path.splitext(filename)[1].lower()


def validate_file_type(content_type: str, allowed_types: list) -> bool:
    """验证文件类型"""
    return content_type in allowed_types


@router.post("/upload/image", response_model=UploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """
    上传图片文件
    
    支持：JPEG, PNG, WebP
    最大：10MB
    """
    try:
        # 验证文件类型
        if not validate_file_type(file.content_type, settings.ALLOWED_IMAGE_TYPES):
            raise HTTPException(
                status_code=400, 
                detail=f"不支持的图片格式。支持：{', '.join(settings.ALLOWED_IMAGE_TYPES)}"
            )
        
        # 读取文件内容
        content = await file.read()
        
        # 验证文件大小
        if len(content) > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"文件大小超过限制（最大{settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB）"
            )
        
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        ext = get_file_extension(file.filename)
        new_filename = f"{file_id}{ext}"
        
        # 创建用户目录
        user_dir = os.path.join(settings.UPLOAD_DIR, "images", user_id or "anonymous")
        os.makedirs(user_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(user_dir, new_filename)
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        # 获取图片信息
        from PIL import Image
        with Image.open(file_path) as img:
            width, height = img.size
            format_type = img.format
        
        return UploadResponse(data={
            "file_id": file_id,
            "filename": new_filename,
            "original_name": file.filename,
            "content_type": file.content_type,
            "size": len(content),
            "width": width,
            "height": height,
            "format": format_type,
            "url": f"/uploads/images/{user_id or 'anonymous'}/{new_filename}",
            "upload_time": datetime.utcnow().isoformat()
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.post("/upload/audio", response_model=UploadResponse)
async def upload_audio(
    file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """
    上传音频文件
    
    支持：WAV, MP3, M4A, WebM
    最大：50MB
    """
    try:
        # 验证文件类型
        if not validate_file_type(file.content_type, settings.ALLOWED_AUDIO_TYPES):
            raise HTTPException(
                status_code=400,
                detail=f"不支持的音频格式。支持：{', '.join(settings.ALLOWED_AUDIO_TYPES)}"
            )
        
        # 读取文件内容
        content = await file.read()
        
        # 验证文件大小（音频限制50MB）
        max_audio_size = 50 * 1024 * 1024
        if len(content) > max_audio_size:
            raise HTTPException(
                status_code=400,
                detail=f"文件大小超过限制（最大50MB）"
            )
        
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        ext = get_file_extension(file.filename)
        new_filename = f"{file_id}{ext}"
        
        # 创建用户目录
        user_dir = os.path.join(settings.UPLOAD_DIR, "audio", user_id or "anonymous")
        os.makedirs(user_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(user_dir, new_filename)
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        return UploadResponse(data={
            "file_id": file_id,
            "filename": new_filename,
            "original_name": file.filename,
            "content_type": file.content_type,
            "size": len(content),
            "url": f"/uploads/audio/{user_id or 'anonymous'}/{new_filename}",
            "upload_time": datetime.utcnow().isoformat()
        })
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.post("/upload/batch")
async def upload_batch(
    files: list[UploadFile] = File(...),
    user_id: Optional[str] = Form(None)
):
    """
    批量上传文件
    """
    results = []
    errors = []
    
    for file in files:
        try:
            # 根据类型路由
            if file.content_type in settings.ALLOWED_IMAGE_TYPES:
                # 处理图片
                content = await file.read()
                file_id = str(uuid.uuid4())
                ext = get_file_extension(file.filename)
                new_filename = f"{file_id}{ext}"
                
                user_dir = os.path.join(settings.UPLOAD_DIR, "images", user_id or "anonymous")
                os.makedirs(user_dir, exist_ok=True)
                
                file_path = os.path.join(user_dir, new_filename)
                async with aiofiles.open(file_path, 'wb') as f:
                    await f.write(content)
                
                results.append({
                    "file_id": file_id,
                    "filename": new_filename,
                    "type": "image",
                    "status": "success"
                })
                
            elif file.content_type in settings.ALLOWED_AUDIO_TYPES:
                # 处理音频
                content = await file.read()
                file_id = str(uuid.uuid4())
                ext = get_file_extension(file.filename)
                new_filename = f"{file_id}{ext}"
                
                user_dir = os.path.join(settings.UPLOAD_DIR, "audio", user_id or "anonymous")
                os.makedirs(user_dir, exist_ok=True)
                
                file_path = os.path.join(user_dir, new_filename)
                async with aiofiles.open(file_path, 'wb') as f:
                    await f.write(content)
                
                results.append({
                    "file_id": file_id,
                    "filename": new_filename,
                    "type": "audio",
                    "status": "success"
                })
            else:
                errors.append({
                    "filename": file.filename,
                    "error": "不支持的文件类型"
                })
                
        except Exception as e:
            errors.append({
                "filename": file.filename,
                "error": str(e)
            })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "success_count": len(results),
            "error_count": len(errors),
            "files": results,
            "errors": errors
        }
    }


@router.delete("/upload/{file_type}/{file_id}")
async def delete_file(file_type: str, file_id: str, user_id: Optional[str] = None):
    """
    删除上传的文件
    """
    try:
        # 构建文件路径
        user_dir = os.path.join(settings.UPLOAD_DIR, file_type, user_id or "anonymous")
        
        # 查找文件
        for filename in os.listdir(user_dir):
            if filename.startswith(file_id):
                file_path = os.path.join(user_dir, filename)
                os.remove(file_path)
                return {"code": 200, "message": "文件已删除"}
        
        raise HTTPException(status_code=404, detail="文件不存在")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.get("/upload/list/{user_id}")
async def list_files(user_id: str, file_type: Optional[str] = None):
    """
    列出用户上传的文件
    """
    files = []
    
    types_to_list = [file_type] if file_type else ["images", "audio"]
    
    for ftype in types_to_list:
        user_dir = os.path.join(settings.UPLOAD_DIR, ftype, user_id)
        if os.path.exists(user_dir):
            for filename in os.listdir(user_dir):
                file_path = os.path.join(user_dir, filename)
                stat = os.stat(file_path)
                files.append({
                    "file_id": filename.split('.')[0],
                    "filename": filename,
                    "type": ftype,
                    "size": stat.st_size,
                    "upload_time": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "url": f"/uploads/{ftype}/{user_id}/{filename}"
                })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": len(files),
            "files": files
        }
    }
