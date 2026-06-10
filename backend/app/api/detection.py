# -*- coding: utf-8 -*-
"""
检测API - 支持多模态分析（文本、图片、音频）
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
import uuid
from datetime import datetime

from app.services.enhanced_agent import enhanced_agent
from app.services.ocr_service import ocr_service
from app.services.multimodal_processor import multimodal_processor

router = APIRouter()


class DetectRequest(BaseModel):
    text: Optional[str] = None
    user_type: Optional[str] = "general"


@router.post("/detect")
async def detect_text(request: DetectRequest):
    """文本检测"""
    try:
        if not request.text:
            raise HTTPException(status_code=400, detail="请输入检测内容")
        
        report = await enhanced_agent.deep_analyze(
            content=request.text,
            user_context={"user_type": request.user_type}
        )
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "report_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                **report
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detect/image")
async def detect_image(
    image: UploadFile = File(...),
    text: Optional[str] = Form(None),
    user_type: str = Form("general")
):
    """
    图片检测 V3 - 多模态深度分析

    支持上传聊天截图、虚假平台界面、假冒官方文件等，自动进行多轮OCR+视觉分析
    """
    try:
        # 读取图片
        image_data = await image.read()

        # OCR提取文字 + 视觉反诈检测
        ocr_result = ocr_service.analyze_screenshot(image_data)
        extracted_text = ocr_result.get("extracted_text", "")
        enhanced_context = ocr_result.get("enhanced_context", "")

        # 优先使用增强上下文（含视觉检测结果），回退到原始OCR文本
        combined_text = enhanced_context if enhanced_context else extracted_text

        # 合并用户输入
        if text:
            combined_text = f"【用户描述】{text}\n{combined_text}"

        if not combined_text.strip():
            raise HTTPException(status_code=400, detail="无法提取图片内容，请手动输入描述")

        # 执行智能分析
        report = await enhanced_agent.deep_analyze(
            content=combined_text,
            image_text="",
            user_context={
                "user_type": user_type,
                "has_image": True,
                "is_chat_screenshot": ocr_result.get("is_chat", False),
                "is_official_doc": ocr_result.get("is_official_doc", False),
                "is_platform_ui": ocr_result.get("is_platform_ui", False),
                "image_type": ocr_result.get("image_type", "未知"),
                "visual_risk": ocr_result.get("visual_fraud_indicators", {}).get("visual_risk_level", "无"),
                "combined_risk": ocr_result.get("combined_risk_level", "低")
            }
        )

        # 添加OCR信息（含全部视觉检测结果）
        report["ocr_info"] = {
            "extracted_text": extracted_text[:500] if extracted_text else None,
            "enhanced_context": enhanced_context[:500] if enhanced_context else None,
            "is_chat_screenshot": ocr_result.get("is_chat", False),
            "is_official_document": ocr_result.get("is_official_doc", False),
            "is_platform_ui": ocr_result.get("is_platform_ui", False),
            "image_type": ocr_result.get("image_type", "未知"),
            "chat_analysis": ocr_result.get("analysis", {}),
            "ocr_available": ocr_result.get("has_ocr", False),
            "visual_fraud_indicators": ocr_result.get("visual_fraud_indicators", {}),
            "combined_risk_level": ocr_result.get("combined_risk_level", "低"),
            "ocr_strategy": ocr_result.get("ocr_strategy", "未知")
        }

        return {
            "code": 200,
            "message": "success",
            "data": {
                "report_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                **report
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.post("/detect/multimodal")
async def detect_multimodal(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    user_type: str = Form("general")
):
    """
    多模态检测 V3 - 同时支持文字和图片
    """
    try:
        combined_text = ""
        image_info = None

        # 处理图片
        if image:
            image_data = await image.read()
            ocr_result = ocr_service.analyze_screenshot(image_data)
            enhanced_context = ocr_result.get("enhanced_context", "")
            extracted_text = ocr_result.get("extracted_text", "")

            # 优先使用增强上下文
            if enhanced_context:
                combined_text += enhanced_context + "\n"
            elif extracted_text:
                combined_text += f"【图片文字】{extracted_text}\n"

            image_info = {
                "filename": image.filename,
                "ocr_extracted": bool(extracted_text),
                "is_chat": ocr_result.get("is_chat", False),
                "image_type": ocr_result.get("image_type", "未知"),
                "visual_risk": ocr_result.get("visual_fraud_indicators", {}).get("visual_risk_level", "无"),
                "combined_risk": ocr_result.get("combined_risk_level", "低")
            }

        # 处理文字
        if text:
            combined_text += f"【文字内容】{text}\n"

        if not combined_text.strip():
            raise HTTPException(status_code=400, detail="请提供文字内容或上传图片")

        # 执行分析
        report = await enhanced_agent.deep_analyze(
            content=combined_text,
            image_text="",
            user_context={
                "user_type": user_type,
                "has_image": image is not None,
                **(image_info or {})
            }
        )

        if image_info:
            report["image_info"] = image_info

        return {
            "code": 200,
            "message": "success",
            "data": {
                "report_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                **report
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.post("/detect/audio")
async def detect_audio(
    audio: UploadFile = File(...),
    text: Optional[str] = Form(None),
    user_type: str = Form("general")
):
    """
    音频检测 - 语音转文字 + 反诈分析

    支持格式: WAV, MP3, M4A, AAC, OGG, FLAC, AMR
    """
    try:
        # 验证文件格式
        allowed_formats = ['.wav', '.mp3', '.m4a', '.aac', '.ogg', '.flac', '.amr']
        filename = audio.filename or ""
        file_ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if file_ext and file_ext not in allowed_formats:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的音频格式: {file_ext}，支持: {', '.join(allowed_formats)}"
            )

        # 读取音频数据
        audio_data = await audio.read()

        if len(audio_data) == 0:
            raise HTTPException(status_code=400, detail="音频文件为空")

        # 文件大小限制 (50MB)
        if len(audio_data) > 50 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="音频文件过大，最大支持50MB")

        # 获取音频格式
        audio_format = file_ext.lstrip(".") if file_ext else "wav"

        # 处理音频 - 语音转文字
        audio_result = await multimodal_processor.process(
            content=audio_data,
            content_type="audio",
            metadata={"format": audio_format, "filename": filename}
        )

        extracted_text = audio_result.get("extracted_text", "")
        audio_info = audio_result.get("audio_info", {})
        asr_error = audio_result.get("error", None)

        # 混合模式：优先用音频转文字，失败则用用户描述
        if extracted_text.strip():
            # ASR 成功：转文字结果 + 用户补充描述
            if text:
                content = f"{extracted_text}\n【用户补充】{text}"
            else:
                content = extracted_text
            content_source = "asr"
        elif text and text.strip():
            # ASR 失败但有用户描述：以用户描述为主
            content = f"【用户描述（音频未能识别）】{text}"
            content_source = "user_description"
        else:
            # 都没有
            raise HTTPException(
                status_code=400,
                detail="无法识别音频内容，请在补充描述中输入录音内容以便分析"
            )

        # 执行智能分析
        report = await enhanced_agent.deep_analyze(
            content=content,
            user_context={
                "user_type": user_type,
                "has_audio": True,
                "audio_format": audio_format,
                "audio_duration": audio_info.get("duration", 0),
                "recognizer": audio_result.get("recognizer", "unknown"),
                "content_source": content_source,
                "asr_error": asr_error
            }
        )

        # 添加音频信息
        report["audio_info"] = {
            "filename": filename,
            "format": audio_format,
            "duration": audio_info.get("duration", 0),
            "channels": audio_info.get("channels", 0),
            "sample_rate": audio_info.get("sample_rate", 0),
            "recognizer": audio_result.get("recognizer", "unknown"),
            "content_source": content_source,
            "asr_error": asr_error,
            "extracted_text": extracted_text[:500] if extracted_text else None,
            "user_description": text[:500] if text else None
        }

        return {
            "code": 200,
            "message": "success",
            "data": {
                "report_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                **report
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"音频分析失败: {str(e)}")


@router.get("/detect/fraud-types")
async def get_fraud_types():
    """获取支持的诈骗类型"""
    return {
        "code": 200,
        "data": [
            {"id": "impersonation_borrow", "name": "冒充熟人借钱", "description": "冒充老同学、朋友、亲戚借钱"},
            {"id": "shuadan", "name": "刷单返利", "description": "承诺点赞、关注赚钱，先垫付后被骗"},
            {"id": "impersonation_service", "name": "冒充客服", "description": "冒充电商客服退款、取消业务"},
            {"id": "pig_butcher", "name": "杀猪盘", "description": "感情投资类诈骗"},
            {"id": "impersonation_police", "name": "冒充公检法", "description": "冒充警察、检察院要求转账"},
            {"id": "fake_loan", "name": "虚假贷款", "description": "无抵押贷款，先收各种费用"},
            {"id": "lottery", "name": "虚假中奖", "description": "中奖领奖需先交手续费"},
            {"id": "game_trade", "name": "游戏交易", "description": "游戏账号装备交易诈骗"},
            {"id": "blackmail", "name": "裸聊敲诈", "description": "视频裸聊后勒索"},
            {"id": "phishing", "name": "钓鱼链接", "description": "虚假链接盗取信息"},
            {"id": "ai_deepfake", "name": "AI换脸诈骗", "description": "利用AI伪造熟人视频/语音借钱"},
            {"id": "elderly_fraud", "name": "养老诈骗", "description": "以养老投资、保健品等针对老年人诈骗"},
            {"id": "crypto_fraud", "name": "虚拟货币诈骗", "description": "推荐虚假交易平台或空气币"},
            {"id": "boss_impersonation", "name": "冒充领导诈骗", "description": "冒充公司老板要求紧急转账"},
            {"id": "credit_repair", "name": "征信修复诈骗", "description": "声称可修复征信记录骗取费用"},
            {"id": "student_loan", "name": "注销校园贷诈骗", "description": "冒充平台客服以影响征信为由诈骗"},
            {"id": "flight_fraud", "name": "机票退改签诈骗", "description": "冒充航空公司航班取消理赔"},
            {"id": "fake_recruitment", "name": "虚假招聘诈骗", "description": "高薪招聘收取培训费押金"},
            {"id": "health_product", "name": "保健品诈骗", "description": "虚假宣传保健品功效骗取钱财"},
            {"id": "delivery_fraud", "name": "快递丢失理赔诈骗", "description": "冒充快递公司包裹丢失赔偿"},
            {"id": "etc_fraud", "name": "ETC诈骗", "description": "冒充ETC/交管发送钓鱼链接"},
            {"id": "medical_insurance", "name": "医保社保诈骗", "description": "冒充医保社保发送停用短信"},
            {"id": "military_procurement", "name": "冒充消防武警采购诈骗", "description": "冒充军警以采购物资为由诈骗"},
            {"id": "points_redemption", "name": "积分兑换诈骗", "description": "冒充运营商积分到期钓鱼"},
            {"id": "training_refund", "name": "培训退费诈骗", "description": "冒充培训机构先充值后退款"}
        ]
    }
