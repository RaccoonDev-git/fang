"""
多模态处理服务
支持文本、图像、音频的处理和融合
"""
import os
import io
import asyncio
import base64
from typing import Dict, Any, Optional, List, Union
from PIL import Image
import numpy as np
from loguru import logger

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    from paddleocr import PaddleOCR
    PADDLEOCR_AVAILABLE = True
except ImportError:
    PADDLEOCR_AVAILABLE = False

try:
    import speech_recognition as sr
    from pydub import AudioSegment
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False

from app.core.config import settings


class MultimodalProcessor:
    """
    多模态处理器
    
    支持：
    1. 文本处理
    2. 图像处理（OCR、场景识别）
    3. 音频处理（ASR、声纹识别）
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.ocr_engine = None
        self.speech_recognizer = None
        
        self._initialized = True
    
    def initialize(self):
        """初始化多模态处理器"""
        try:
            # 初始化OCR
            if PADDLEOCR_AVAILABLE and settings.OCR_ENABLED:
                logger.info("正在初始化OCR引擎...")
                self.ocr_engine = PaddleOCR(
                    use_angle_cls=True,
                    lang='ch',
                    show_log=False
                )
                logger.info("OCR引擎初始化完成")
            
            # 初始化语音识别
            if SPEECH_AVAILABLE and settings.ASR_ENABLED:
                logger.info("正在初始化语音识别...")
                self.speech_recognizer = sr.Recognizer()
                logger.info("语音识别初始化完成")
            
        except Exception as e:
            logger.error(f"多模态处理器初始化失败: {e}")
    
    async def process(
        self,
        content: Union[str, bytes],
        content_type: str,
        metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        处理多模态输入
        
        Args:
            content: 内容（文本字符串或二进制数据）
            content_type: 内容类型 (text/image/audio)
            metadata: 元数据
        
        Returns:
            处理结果
        """
        metadata = metadata or {}
        
        try:
            if content_type == "text":
                return await self._process_text(content, metadata)
            
            elif content_type == "image":
                return await self._process_image(content, metadata)
            
            elif content_type == "audio":
                return await self._process_audio(content, metadata)
            
            else:
                return {
                    "success": False,
                    "error": f"不支持的内容类型: {content_type}",
                    "extracted_text": ""
                }
                
        except Exception as e:
            logger.error(f"多模态处理失败 [{content_type}]: {e}")
            return {
                "success": False,
                "error": str(e),
                "extracted_text": ""
            }
    
    async def _process_text(
        self, 
        text: str, 
        metadata: Dict
    ) -> Dict[str, Any]:
        """处理文本"""
        # 文本预处理
        processed_text = self._preprocess_text(text)
        
        return {
            "success": True,
            "content_type": "text",
            "extracted_text": processed_text,
            "original_length": len(text),
            "processed_length": len(processed_text),
            "features": self._extract_text_features(processed_text)
        }
    
    async def _process_image(
        self,
        image_data: bytes,
        metadata: Dict
    ) -> Dict[str, Any]:
        """处理图像"""
        result = {
            "success": True,
            "content_type": "image",
            "extracted_text": "",
            "ocr_results": [],
            "image_info": {}
        }
        
        try:
            # 加载图像
            image = Image.open(io.BytesIO(image_data))
            result["image_info"] = {
                "format": image.format,
                "size": image.size,
                "mode": image.mode
            }
            
            # OCR识别
            if self.ocr_engine and settings.OCR_ENABLED:
                # 保存为临时文件
                temp_path = f"/tmp/ocr_{id(image_data)}.png"
                image.save(temp_path)
                
                try:
                    ocr_result = self.ocr_engine.ocr(temp_path, cls=True)
                    
                    if ocr_result and ocr_result[0]:
                        texts = []
                        for line in ocr_result[0]:
                            if line:
                                text = line[1][0]  # 提取文本
                                confidence = line[1][1]  # 置信度
                                texts.append(text)
                                result["ocr_results"].append({
                                    "text": text,
                                    "confidence": float(confidence)
                                })
                        
                        result["extracted_text"] = "\n".join(texts)
                
                finally:
                    # 清理临时文件
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
            
            # 场景识别（简化版）
            result["scene_type"] = self._classify_image_scene(image)
            
            # 提取视觉特征
            result["visual_features"] = self._extract_visual_features(image)
            
        except Exception as e:
            logger.error(f"图像处理失败: {e}")
            result["success"] = False
            result["error"] = str(e)
        
        return result
    
    async def _process_audio(
        self,
        audio_data: bytes,
        metadata: Dict
    ) -> Dict[str, Any]:
        """处理音频 - 语音转文字（使用 DashScope Paraformer API）"""
        result = {
            "success": True,
            "content_type": "audio",
            "extracted_text": "",
            "audio_info": {}
        }

        try:
            import httpx
            import base64

            audio_format = metadata.get("format", "wav")
            result["audio_info"] = {"format": audio_format, "size_bytes": len(audio_data)}

            api_key = settings.MOONSHOT_API_KEY
            if not api_key:
                result["error"] = "未配置语音识别 API"
                return result

            audio_b64 = base64.b64encode(audio_data).decode("utf-8")
            mime_map = {
                "wav": "audio/wav", "mp3": "audio/mpeg",
                "m4a": "audio/mp4", "aac": "audio/aac",
                "ogg": "audio/ogg", "flac": "audio/flac", "amr": "audio/amr",
            }
            mime_type = mime_map.get(audio_format, "audio/wav")

            # 提交异步 ASR 任务
            submit_url = "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription"
            submit_headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "X-DashScope-Async": "enable",
            }
            payload = {
                "model": "paraformer-v2",
                "input": {
                    "file_urls": [f"data:{mime_type};base64,{audio_b64}"]
                },
                "parameters": {
                    "language_hints": ["zh"]
                }
            }

            async with httpx.AsyncClient(timeout=60) as client:
                resp = await client.post(submit_url, headers=submit_headers, json=payload)

                if resp.status_code != 200:
                    result["error"] = f"ASR 提交失败: {resp.status_code}"
                    return result

                task_id = resp.json().get("output", {}).get("task_id")
                if not task_id:
                    result["error"] = "ASR 未返回 task_id"
                    return result

                # 轮询结果（最多等 60 秒）
                for _ in range(20):
                    await asyncio.sleep(3)
                    poll_url = f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}"
                    poll_resp = await client.get(poll_url, headers={"Authorization": f"Bearer {api_key}"})
                    task_status = poll_resp.json().get("output", {}).get("task_status", "")

                    if task_status == "SUCCEEDED":
                        results = poll_resp.json().get("output", {}).get("results", [])
                        for r in results:
                            if r.get("transcription_url"):
                                tr_resp = await client.get(r["transcription_url"])
                                tr_data = tr_resp.json()
                                texts = [s.get("text", "") for s in tr_data.get("transcripts", [])]
                                result["extracted_text"] = "".join(texts)
                                result["recognizer"] = "paraformer-v2"
                                # 从返回的 segments 估算时长
                                segments = tr_data.get("transcripts", [])
                                if segments:
                                    last = segments[-1]
                                    result["audio_info"]["duration"] = last.get("end_time", 0) / 1000
                        break
                    elif task_status in ("FAILED", "CANCELED"):
                        result["error"] = f"ASR 任务失败: {task_status}"
                        break

        except Exception as e:
            logger.error(f"音频处理失败: {e}")
            result["success"] = False
            result["error"] = str(e)

        return result
    
    def _preprocess_text(self, text: str) -> str:
        """文本预处理"""
        # 去除多余空白
        text = " ".join(text.split())
        
        # 去除特殊字符
        text = text.replace("\u200b", "").replace("\ufeff", "")
        
        return text.strip()
    
    def _extract_text_features(self, text: str) -> Dict[str, Any]:
        """提取文本特征"""
        features = {
            "length": len(text),
            "char_count": len(text.replace(" ", "").replace("\n", "")),
            "line_count": text.count("\n") + 1,
            "has_url": "http" in text or "www." in text,
            "has_phone": any(c.isdigit() for c in text) and len([c for c in text if c.isdigit()]) >= 11,
            "has_money": any(kw in text for kw in ["元", "块", "钱", "￥", "$"]),
        }
        
        # 风险关键词
        risk_keywords = [
            "转账", "汇款", "验证码", "密码", "银行卡", "安全账户",
            "保证金", "解冻费", "手续费", "退款", "理赔", "刷单"
        ]
        
        detected_keywords = [kw for kw in risk_keywords if kw in text]
        features["risk_keywords"] = detected_keywords
        features["risk_score"] = len(detected_keywords) / len(risk_keywords)
        
        return features
    
    def _classify_image_scene(self, image: Image.Image) -> str:
        """分类图像场景（简化版）"""
        # 基于图像特征的简单分类
        width, height = image.size
        
        # 判断是否为聊天截图
        aspect_ratio = width / height
        if 0.4 < aspect_ratio < 0.6:
            return "chat_screenshot"  # 聊天截图
        elif aspect_ratio > 1.5:
            return "landscape"
        else:
            return "unknown"
    
    def _extract_visual_features(self, image: Image.Image) -> Dict[str, Any]:
        """提取视觉特征"""
        features = {}
        
        # 基本属性
        features["size"] = image.size
        features["aspect_ratio"] = image.size[0] / image.size[1]
        
        # 颜色分析
        if image.mode == "RGB":
            # 转换为numpy数组
            img_array = np.array(image)
            
            # 计算平均颜色
            avg_color = np.mean(img_array, axis=(0, 1))
            features["avg_color"] = avg_color.tolist()
            
            # 判断是否为夜间截图（偏暗）
            brightness = np.mean(np.dot(img_array[...,:3], [0.299, 0.587, 0.114]))
            features["brightness"] = float(brightness)
            features["is_dark"] = brightness < 100
        
        return features

    async def fuse_modalities(
        self,
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        融合多模态结果
        
        Args:
            results: 各模态处理结果列表
        """
        fused_text_parts = []
        total_risk_score = 0
        risk_indicators = []
        
        for result in results:
            if not result.get("success"):
                continue
            
            content_type = result.get("content_type", "")
            
            # 提取文本
            extracted = result.get("extracted_text", "")
            if extracted:
                fused_text_parts.append(f"[{content_type.upper()}] {extracted}")
            
            # 合并风险指标
            if content_type == "text":
                features = result.get("features", {})
                total_risk_score += features.get("risk_score", 0) * 0.4
                risk_indicators.extend(features.get("risk_keywords", []))
            
            elif content_type == "image":
                # 图片OCR结果的风险分析
                ocr_results = result.get("ocr_results", [])
                for ocr in ocr_results:
                    text = ocr.get("text", "")
                    if any(kw in text for kw in ["转账", "验证码", "密码"]):
                        total_risk_score += 0.3
                        risk_indicators.append("image_risk_keyword")
            
            elif content_type == "audio":
                # 音频特征
                audio_features = result.get("audio_features", {})
                if audio_features.get("is_robot_like"):
                    total_risk_score += 0.2
                    risk_indicators.append("robot_voice")
        
        # 综合风险评分
        final_risk_score = min(total_risk_score, 1.0)
        
        return {
            "fused_text": "\n\n".join(fused_text_parts),
            "risk_score": final_risk_score,
            "risk_level": self._score_to_level(final_risk_score),
            "risk_indicators": list(set(risk_indicators)),
            "modalities": [r.get("content_type") for r in results if r.get("success")]
        }
    
    def _score_to_level(self, score: float) -> str:
        """风险分数转等级"""
        if score >= 0.8:
            return "critical"
        elif score >= 0.6:
            return "high"
        elif score >= 0.4:
            return "medium"
        elif score >= 0.2:
            return "low"
        return "safe"
    
    def is_available(self, modality: str) -> bool:
        """检查某模态是否可用"""
        if modality == "text":
            return True
        elif modality == "image":
            return PADDLEOCR_AVAILABLE and settings.OCR_ENABLED
        elif modality == "audio":
            return SPEECH_AVAILABLE and settings.ASR_ENABLED
        return False


# 全局处理器实例
multimodal_processor = MultimodalProcessor()
