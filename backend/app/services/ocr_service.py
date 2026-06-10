# -*- coding: utf-8 -*-
"""
OCR图片识别服务 V3 - 专为反诈场景优化的多模态分析
支持多轮预处理、视觉级反诈检测、结构化聊天分析
配置指向 D:/ocr/tessdata 路径
"""
import io
import os
import re
from typing import Dict, List, Any, Optional
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageStat
from loguru import logger


# Tesseract 配置
TESSERACT_PATH = os.environ.get('TESSERACT_CMD', r'D:\ocr\tesseract.exe')
TESSDATA_PATH = os.environ.get('TESSDATA_PREFIX', r'D:\ocr\tessdata').rstrip('\\/')


class OCRService:
    """OCR服务 V3 - 反诈专项优化"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = False
            self.tesseract_available = False

    def initialize(self):
        """初始化OCR服务"""
        try:
            import pytesseract

            tesseract_exe = TESSERACT_PATH.replace('/', '\\')
            if os.path.exists(tesseract_exe):
                pytesseract.pytesseract.tesseract_cmd = tesseract_exe

                tessdata_dir = TESSDATA_PATH.replace('/', '\\')
                chi_sim_path = os.path.join(tessdata_dir, 'chi_sim.traineddata')

                if os.path.exists(chi_sim_path):
                    self.tesseract_available = True
                    logger.info(f"OCR服务V3初始化完成 - Tesseract: {tesseract_exe}")
                else:
                    logger.warning(f"中文语言包未找到: {chi_sim_path}")
                    eng_path = os.path.join(tessdata_dir, 'eng.traineddata')
                    if os.path.exists(eng_path):
                        self.tesseract_available = True
                        logger.info("英文OCR可用（回退模式）")
            else:
                logger.warning(f"Tesseract 未找到: {tesseract_exe}")

        except ImportError:
            logger.warning("pytesseract 未安装")
        except Exception as e:
            logger.error(f"OCR初始化失败: {e}")

        self.initialized = True

    # ============================================================
    # 图片预处理方法（多策略）
    # ============================================================

    def _preprocess_adaptive(self, image: Image.Image) -> Image.Image:
        """自适应预处理 - 适合聊天截图和UI界面"""
        try:
            if image.mode != 'L':
                image = image.convert('L')
            # 自适应对比度增强
            stat = ImageStat.Stat(image)
            mean_val = stat.mean[0]
            enhancer = ImageEnhance.Contrast(image)
            factor = 2.5 if mean_val > 128 else 1.8
            image = enhancer.enhance(factor)
            # 锐化
            image = image.filter(ImageFilter.SHARPEN)
            # 自适应二值化：基于图片平均亮度
            threshold = 128 if mean_val > 128 else 100
            image = image.point(lambda p: 255 if p > threshold else 0)
            return image
        except Exception as e:
            logger.warning(f"自适应预处理失败: {e}")
            return image

    def _preprocess_high_contrast(self, image: Image.Image) -> Image.Image:
        """高对比度预处理 - 适合文字模糊的图片"""
        try:
            if image.mode != 'L':
                image = image.convert('L')
            # 强对比度
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(3.0)
            # 强锐化
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(3.0)
            # 去噪
            image = image.filter(ImageFilter.MedianFilter(size=3))
            # 低阈值二值化——捕获浅色文字
            image = image.point(lambda p: 255 if p > 100 else 0)
            return image
        except Exception as e:
            logger.warning(f"高对比度预处理失败: {e}")
            return image

    def _preprocess_color_channel(self, image: Image.Image, channel: str = 'R') -> Image.Image:
        """按颜色通道分离 - 适合彩色聊天截图（绿底白字/蓝底白字等）"""
        try:
            if image.mode == 'RGBA':
                image = image.convert('RGB')
            if image.mode != 'RGB':
                return image
            r, g, b = image.split()
            if channel == 'R':
                return self._preprocess_adaptive(r)
            elif channel == 'G':
                return self._preprocess_adaptive(g)
            elif channel == 'B':
                return self._preprocess_adaptive(b)
            return image
        except Exception as e:
            logger.warning(f"颜色通道预处理失败: {e}")
            return image

    def _preprocess_inverted(self, image: Image.Image) -> Image.Image:
        """反色预处理 - 适合深色背景的截图"""
        try:
            if image.mode == 'RGBA':
                image = image.convert('RGB')
            if image.mode != 'L':
                image = image.convert('L')
            stat = ImageStat.Stat(image)
            mean_val = stat.mean[0]
            # 只有暗色背景（平均亮度<100）才反色
            if mean_val < 100:
                image = ImageOps.invert(image)
                enhancer = ImageEnhance.Contrast(image)
                image = enhancer.enhance(2.0)
                image = image.point(lambda p: 255 if p > 140 else 0)
            return image
        except Exception as e:
            logger.warning(f"反色预处理失败: {e}")
            return image

    def _upscale_image(self, image: Image.Image, min_width: int = 800) -> Image.Image:
        """放大低分辨率图片以提升OCR效果"""
        try:
            width, height = image.size
            if width < min_width:
                ratio = min_width / width
                new_size = (min_width, int(height * ratio))
                image = image.resize(new_size, Image.LANCZOS)
                logger.info(f"图片放大: {width}x{height} -> {new_size[0]}x{new_size[1]}")
            return image
        except Exception as e:
            logger.warning(f"图片放大失败: {e}")
            return image

    # ============================================================
    # OCR多轮识别引擎
    # ============================================================

    def _ocr_with_config(self, image: Image.Image, psm: int = 6, oem: int = 3) -> str:
        """执行单次OCR识别"""
        try:
            import pytesseract
            tessdata_dir = TESSDATA_PATH.replace('/', '\\')
            os.environ['TESSDATA_PREFIX'] = tessdata_dir + '\\'

            chi_sim_path = os.path.join(tessdata_dir, 'chi_sim.traineddata')
            eng_path = os.path.join(tessdata_dir, 'eng.traineddata')

            if os.path.exists(chi_sim_path) and os.path.exists(eng_path):
                lang = 'chi_sim+eng'
            elif os.path.exists(eng_path):
                lang = 'eng'
            else:
                return ""

            config = f'--oem {oem} --psm {psm}'
            text = pytesseract.image_to_string(image, lang=lang, config=config)
            return text
        except Exception as e:
            logger.error(f"OCR执行失败: {e}")
            return ""

    def _multi_pass_ocr(self, image: Image.Image) -> tuple:
        """
        多轮OCR识别：使用不同预处理策略和PSM模式
        返回 (最佳文本, 使用的预处理标签)
        """
        results = []

        # 策略1: 原图 PSM 6 (统一文本块)
        text = self._ocr_with_config(image, psm=6)
        results.append(("原图-PSM6", text))

        # 策略2: 原图 PSM 3 (自动)
        text = self._ocr_with_config(image, psm=3)
        results.append(("原图-PSM3", text))

        # 策略3: 自适应预处理
        pre1 = self._preprocess_adaptive(image)
        text = self._ocr_with_config(pre1, psm=6)
        results.append(("自适应-PSM6", text))

        # 策略4: 高对比度预处理
        pre2 = self._preprocess_high_contrast(image)
        text = self._ocr_with_config(pre2, psm=6)
        results.append(("高对比-PSM6", text))

        # 策略5: 反色预处理（暗色背景截图）
        pre3 = self._preprocess_inverted(image)
        text = self._ocr_with_config(pre3, psm=6)
        results.append(("反色-PSM6", text))

        # 策略6: 绿色通道（微信聊天绿底）
        if image.mode in ('RGB', 'RGBA'):
            pre4 = self._preprocess_color_channel(image, 'G')
            text = self._ocr_with_config(pre4, psm=6)
            results.append(("绿色通道-PSM6", text))

        # 选择最佳结果：选字符数最多且包含中文的
        best_text = ""
        best_label = "无"
        max_chars = 0

        for label, text in results:
            clean = text.strip()
            char_count = len(clean)
            has_chinese = any('一' <= c <= '鿿' for c in clean)

            # 优先选择：有中文 + 字符数多
            if has_chinese and char_count > max_chars:
                best_text = clean
                best_label = label
                max_chars = char_count
            # 无中文但有文字且当前无结果
            elif not has_chinese and char_count > max_chars and max_chars == 0:
                best_text = clean
                best_label = label
                max_chars = char_count

        logger.info(f"多轮OCR完成，最佳策略: {best_label}，识别 {len(best_text)} 字符")
        return best_text, best_label

    # ============================================================
    # 视觉级反诈检测
    # ============================================================

    def _detect_visual_fraud(self, image: Image.Image, text: str) -> Dict[str, Any]:
        """视觉层面反诈特征检测"""
        indicators = []
        width, height = image.size

        # ---- 图片尺寸与比例分析 ----
        aspect_ratio = width / height if height > 0 else 0

        # 聊天截图比例特征（手机竖屏截图）
        if 0.4 < aspect_ratio < 0.65 and height > 1000:
            indicators.append({"type": "layout", "desc": "手机竖屏截图(疑似聊天记录)", "weight": 0.15})

        # 官方文件比例（A4纸比例 ~0.707）
        if 0.65 < aspect_ratio < 0.8 and width > 500:
            indicators.append({"type": "layout", "desc": "文件/通知类截图比例", "weight": 0.10})

        # ---- 颜色分析 ----
        if image.mode in ('RGB', 'RGBA'):
            try:
                rgb_img = image.convert('RGB') if image.mode == 'RGBA' else image
                # 采样分析
                small = rgb_img.resize((100, 100))
                pixels = list(small.getdata())

                # 检测红色印章（政府文件特征）
                red_pixels = sum(1 for r, g, b in pixels if r > 180 and g < 80 and b < 80)
                if red_pixels > 200:  # 超过2%像素是红色
                    indicators.append({"type": "visual", "desc": "疑似包含红色印章/公章(政府文件)", "weight": 0.25})

                # 检测绿色气泡（微信聊天特征）
                green_pixels = sum(1 for r, g, b in pixels if g > 150 and r < 100 and b < 100)
                if green_pixels > 300:
                    indicators.append({"type": "visual", "desc": "疑似微信聊天界面(绿色气泡)", "weight": 0.12})

                # 检测蓝色主题（支付宝/银行APP特征）
                blue_pixels = sum(1 for r, g, b in pixels if b > 150 and r < 80 and g < 120)
                if blue_pixels > 300:
                    indicators.append({"type": "visual", "desc": "疑似金融/支付APP界面(蓝色主题)", "weight": 0.10})

                # 检测大面积白色背景+黑色文字（文档特征）
                light_pixels = sum(1 for r, g, b in pixels if r > 200 and g > 200 and b > 200)
                dark_pixels = sum(1 for r, g, b in pixels if r < 50 and g < 50 and b < 50)
                if light_pixels > 7000 and dark_pixels > 200:
                    indicators.append({"type": "visual", "desc": "白底黑字文档(疑似通知/通缉令)", "weight": 0.15})
            except Exception as e:
                logger.warning(f"颜色分析失败: {e}")

        # ---- 文字内容触发的视觉类别 ----
        text_visual_map = {
            "通缉": {"desc": "疑似通缉令/逮捕令文件", "weight": 0.30},
            "逮捕": {"desc": "疑似逮捕令/法律文书", "weight": 0.30},
            "公安局": {"desc": "疑似公安机关文件", "weight": 0.25},
            "检察院": {"desc": "疑似检察机关文件", "weight": 0.25},
            "法院": {"desc": "疑似法院文件/传票", "weight": 0.25},
            "安全账户": {"desc": "公检法诈骗经典话术截图", "weight": 0.35},
            "通缉令": {"desc": "通缉令截图(高概率诈骗)", "weight": 0.40},
            "警官证": {"desc": "伪造警官证/证件截图", "weight": 0.35},
            "协查通知": {"desc": "伪造协查通知截图", "weight": 0.30},
        }
        for keyword, info in text_visual_map.items():
            if keyword in text:
                indicators.append({"type": "document", "desc": info["desc"], "weight": info["weight"]})

        # ---- QR码检测提示 ----
        qr_hints = ["二维码", "扫一扫", "扫码", "长按识别", "QR"]
        if any(h in text for h in qr_hints):
            indicators.append({"type": "qr", "desc": "图片包含二维码引导(高风险)", "weight": 0.30})

        # ---- 计算视觉风险分数 ----
        if indicators:
            total_weight = sum(i["weight"] for i in indicators)
            if total_weight >= 0.6:
                visual_risk = "极高"
            elif total_weight >= 0.4:
                visual_risk = "高"
            elif total_weight >= 0.2:
                visual_risk = "中"
            else:
                visual_risk = "低"
        else:
            total_weight = 0
            visual_risk = "无"

        return {
            "has_visual_indicators": len(indicators) > 0,
            "indicators": [i["desc"] for i in indicators],
            "total_weight": round(total_weight, 2),
            "visual_risk_level": visual_risk
        }

    # ============================================================
    # 文本清洗
    # ============================================================

    def _clean_ocr_text(self, text: str) -> str:
        """清洗OCR识别文本"""
        if not text:
            return ""
        # 去除多余空白
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        # 去除OCR常见噪声字符
        text = re.sub(r'[|]', '', text)  # OCR常见噪声
        # 合并被换行打断的句子
        text = re.sub(r'(?<=[^。！？\n])\n(?=[^。！？\n])', '', text)
        # 去除纯符号行
        lines = [l.strip() for l in text.split('\n')]
        lines = [l for l in lines if len(l) > 1 or any('一' <= c <= '鿿' for c in l)]
        return '\n'.join(lines).strip()

    # ============================================================
    # 主识别流程
    # ============================================================

    def extract_text(self, image_data: bytes) -> Dict[str, Any]:
        """从图片提取文字 V3 - 多轮OCR + 视觉检测"""
        try:
            image = Image.open(io.BytesIO(image_data))
            width, height = image.size
            logger.info(f"OCR V3 开始处理: {width}x{height}, 格式={image.format}")

            # 转RGB确保兼容性
            if image.mode == 'RGBA':
                image = image.convert('RGB')

            extracted_text = ""
            lang_used = "none"
            ocr_label = "无"
            upscaled = False

            if self.tesseract_available:
                try:
                    # 小图先放大
                    if width < 800 or height < 800:
                        image = self._upscale_image(image, min_width=800)
                        upscaled = True
                        width, height = image.size

                    # 多轮OCR识别
                    extracted_text, ocr_label = self._multi_pass_ocr(image)

                    # 清洗文本
                    extracted_text = self._clean_ocr_text(extracted_text)

                    lang_used = "chi_sim+eng"

                    logger.info(f"OCR V3完成: 策略={ocr_label}, 字符数={len(extracted_text)}"
                                f"{' (已放大)' if upscaled else ''}")

                except Exception as e:
                    logger.error(f"OCR识别失败: {e}")
                    extracted_text = ""

            # ---- 视觉级反诈检测 ----
            visual_fraud = self._detect_visual_fraud(image, extracted_text)

            # ---- 判定图片类型 ----
            is_chat = self._is_chat_screenshot_v2(extracted_text, width, height, visual_fraud)
            is_official_doc = self._is_official_document(extracted_text, visual_fraud)
            is_platform_ui = self._is_platform_ui(extracted_text, visual_fraud)

            image_type = "聊天截图" if is_chat else ("官方文件" if is_official_doc else ("平台界面" if is_platform_ui else "其他"))

            # ---- 内容分析 ----
            chat_analysis = self._analyze_content_v2(extracted_text, is_chat, image_type)

            # ---- 融合视觉+文字风险 ----
            text_risk = chat_analysis.get("risk_level", "低")
            visual_risk = visual_fraud.get("visual_risk_level", "无")

            # 综合风险等级：取最高
            risk_order = {"无": 0, "低": 1, "中": 2, "高": 3, "极高": 4}
            combined_risk_num = max(
                risk_order.get(text_risk, 0),
                risk_order.get(visual_risk, 0)
            )
            combined_risk = [k for k, v in risk_order.items() if v == combined_risk_num][0]

            # ---- 生成反诈增强文本 ----
            enhanced_context = self._build_enhanced_context(
                extracted_text, visual_fraud, chat_analysis, image_type, is_chat
            )

            return {
                "success": True,
                "text": extracted_text.strip(),
                "enhanced_context": enhanced_context,  # 增强后的分析文本
                "image_info": {
                    "width": width,
                    "height": height,
                    "format": image.format,
                    "mode": image.mode,
                    "aspect_ratio": round(width / height, 2) if height > 0 else 0
                },
                "image_type": image_type,
                "is_chat_screenshot": is_chat,
                "is_official_document": is_official_doc,
                "is_platform_ui": is_platform_ui,
                "chat_analysis": chat_analysis,
                "visual_fraud_indicators": visual_fraud,
                "combined_risk_level": combined_risk,
                "ocr_available": self.tesseract_available,
                "lang_used": lang_used,
                "ocr_strategy": ocr_label,
                "upscaled": upscaled,
                "note": "已提取图片文字" if extracted_text else "未识别到文字"
            }

        except Exception as e:
            logger.error(f"OCR处理失败: {e}")
            return {
                "success": False,
                "text": "",
                "error": str(e),
                "is_chat_screenshot": False,
                "note": "图片处理失败"
            }

    def _build_enhanced_context(self, text: str, visual: Dict, chat: Dict,
                                  image_type: str, is_chat: bool) -> str:
        """构建增强版分析上下文，将视觉检测结果融入文字"""
        parts = []

        parts.append(f"【图片类型】{image_type}")

        if visual.get("has_visual_indicators"):
            parts.append(f"【视觉特征】{'; '.join(visual['indicators'])}")
            parts.append(f"【视觉风险】{visual['visual_risk_level']}")

        if text:
            if is_chat:
                parts.append(f"【聊天内容】{text}")
                if chat.get("participants"):
                    parts.append(f"【参与者】{', '.join(chat['participants'])}")
            else:
                parts.append(f"【图片文字】{text}")

        if chat.get("fraud_type_hints"):
            hints = [f"{h['type']}({h['confidence']})" for h in chat["fraud_type_hints"]]
            parts.append(f"【诈骗类型线索】{'; '.join(hints)}")

        if chat.get("suspicious_phrases"):
            unique_phrases = list(set(chat["suspicious_phrases"]))[:10]
            parts.append(f"【可疑词汇】{', '.join(unique_phrases)}")

        return "\n".join(parts)

    # ============================================================
    # 图片类型判定
    # ============================================================

    def _is_chat_screenshot_v2(self, text: str, width: int, height: int, visual: Dict) -> bool:
        """改进的聊天截图判定"""
        score = 0
        aspect = width / height if height > 0 else 0

        # 手机竖屏比例
        if 0.4 < aspect < 0.7:
            score += 2

        # 聊天特征文字
        chat_keywords = ["微信", "QQ", "聊天", "消息", "发送", "回复",
                         "转账", "红包", "语音", "视频通话",
                         "上午", "下午", "昨天", "今天", "星期",
                         "对方正在输入", "已读", "未读", "置顶"]
        score += sum(1 for kw in chat_keywords if kw in text)

        # 时间戳模式
        if re.search(r'\d{1,2}:\d{2}', text):
            score += 1
        if re.search(r'(上午|下午|凌晨|晚上)\s*\d{1,2}:\d{2}', text):
            score += 2

        # 对话模式：有多行以名字+冒号开头
        dialog_lines = len(re.findall(r'^.{2,10}[：:]', text, re.MULTILINE))
        if dialog_lines >= 2:
            score += 2

        # 视觉检测到绿色
        visual_indicators = " ".join(visual.get("indicators", []))
        if "微信" in visual_indicators or "绿色气泡" in visual_indicators:
            score += 2

        return score >= 4

    def _is_official_document(self, text: str, visual: Dict) -> bool:
        """判定是否为官方文件/通缉令等"""
        score = 0

        official_keywords = ["公安局", "检察院", "人民法院", "通缉令", "逮捕令",
                            "协查通报", "警官证", "传唤证", "拘留证", "搜查证",
                            "中华人民共和国", "刑事案件", "立案", "侦查",
                            "公章", "签发", "批准逮捕"]
        score += sum(1 for kw in official_keywords if kw in text)

        visual_indicators = " ".join(visual.get("indicators", []))
        if "红色印章" in visual_indicators:
            score += 3
        if "白底黑字" in visual_indicators:
            score += 1
        if any(kw in visual_indicators for kw in ["通缉令", "逮捕令", "公安机关"]):
            score += 2

        return score >= 2

    def _is_platform_ui(self, text: str, visual: Dict) -> bool:
        """判定是否为虚假平台/APP界面"""
        score = 0

        platform_keywords = ["登录", "注册", "账户", "余额", "充值", "提现",
                            "收益", "日收益", "总资产", "交易", "买入", "卖出",
                            "确认支付", "付款", "收款", "扫码支付",
                            "立即购买", "立即投资", "立即参与"]
        score += sum(1 for kw in platform_keywords if kw in text)

        # 数字密集型（金额、收益等）
        numbers = len(re.findall(r'\d{3,}', text))
        if numbers >= 3:
            score += 2

        visual_indicators = " ".join(visual.get("indicators", []))
        if "金融" in visual_indicators or "支付" in visual_indicators:
            score += 1
        if "蓝色主题" in visual_indicators:
            score += 1

        return score >= 3

    # ============================================================
    # 内容分析 V2
    # ============================================================

    def _analyze_content_v2(self, text: str, is_chat: bool, image_type: str) -> Dict[str, Any]:
        """增强版内容分析"""
        if not text:
            return {"risk_level": "低", "summary": "未识别到文字内容"}

        analysis = {
            "message_count": 0,
            "participants": [],
            "money_mentions": [],
            "suspicious_phrases": [],
            "fraud_type_hints": [],
            "risk_level": "低",
            "summary": ""
        }

        lines = [l.strip() for l in text.split('\n') if l.strip()]
        analysis["message_count"] = len(lines)

        # 提取参与者
        for line in lines:
            match = re.match(r'^([^\d\s：:]{2,15})[：:]', line)
            if match:
                name = match.group(1).strip()
                if not re.match(r'^[\d. \-:]+$', name) and len(name) >= 2:
                    analysis["participants"].append(name)
        analysis["participants"] = list(set(analysis["participants"]))[:5]

        # 检测金额
        money_patterns = [
            r'(\d{2,}[\.,]?\d*)\s*元',
            r'(\d{2,}[\.,]?\d*)\s*块',
            r'[¥￥]\s*(\d+[\.,]?\d*)',
            r'转账[\s:：]*(\d+)',
            r'红包[\s:：]*(\d+)',
            r'汇款[\s:：]*(\d+)',
            r'(\d+[\.,]?\d*)\s*[万亿千百]',
        ]
        for pattern in money_patterns:
            matches = re.findall(pattern, text)
            analysis["money_mentions"].extend(matches)

        # 检测可疑话术（使用增强的关键词库）
        suspicious_keywords = {
            "资金操作": {
                "keywords": ["转账", "汇款", "打款", "付款", "收款", "银行卡", "密码", "验证码", "银行卡号", "支付宝", "微信支付"],
                "risk_weight": 0.12
            },
            "诈骗话术": {
                "keywords": ["安全账户", "保证金", "解冻费", "包装费", "刷单", "返利", "垫付", "备用金", "百万保障", "屏幕共享"],
                "risk_weight": 0.22
            },
            "投资诱导": {
                "keywords": ["投资", "理财", "收益", "赚钱", "内幕", "稳赚", "投注", "博彩", "交易所", "USDT", "比特币", "虚拟币", "挖矿", "合约"],
                "risk_weight": 0.16
            },
            "身份伪装": {
                "keywords": ["客服", "警察", "公安", "检察院", "法院", "领导", "老板", "老总", "董事长", "消防", "武警", "军官"],
                "risk_weight": 0.10
            },
            "紧急施压": {
                "keywords": ["立即", "马上", "赶快", "赶紧", "限时", "过期", "最后", "错过", "机会难得"],
                "risk_weight": 0.08
            },
            "信息隔离": {
                "keywords": ["保密", "别告诉", "不要跟别人说", "私密", "私下", "不要声张", "单独联系"],
                "risk_weight": 0.12
            },
            "下载引导": {
                "keywords": ["下载APP", "扫码", "链接", "点击", "安装", "注册"],
                "risk_weight": 0.10
            },
            "AI诈骗": {
                "keywords": ["换脸", "AI视频", "我是本人", "你看是我", "视频确认", "合成"],
                "risk_weight": 0.18
            },
            "养老保健品": {
                "keywords": ["养老", "以房养老", "保健品", "包治", "免费体检", "养老服务", "特效药", "祖传秘方"],
                "risk_weight": 0.16
            },
            "校园贷征信": {
                "keywords": ["校园贷", "注销", "学生账户", "影响征信", "花呗", "借呗", "征信修复", "洗白", "黑名单"],
                "risk_weight": 0.16
            },
            "出行钓鱼": {
                "keywords": ["航班取消", "改签", "ETC过期", "高速认证", "延误理赔", "机票", "退票"],
                "risk_weight": 0.14
            },
            "医保社保": {
                "keywords": ["医保", "社保", "停用", "异常", "补贴", "电子社保卡", "医保卡"],
                "risk_weight": 0.14
            },
            "积分兑换": {
                "keywords": ["积分", "清零", "兑换", "现金红包", "即将到期"],
                "risk_weight": 0.12
            },
            "快递理赔": {
                "keywords": ["快递", "包裹", "丢失", "赔偿", "运费险", "菜鸟", "扫码退款"],
                "risk_weight": 0.14
            },
            "心理操控": {
                "keywords": ["错过就没有", "最后机会", "再不处理就", "限时抢购", "名额有限", "仅限今天"],
                "risk_weight": 0.08
            }
        }

        total_risk = 0.0
        for category, info in suspicious_keywords.items():
            hits = [kw for kw in info["keywords"] if kw in text]
            if hits:
                analysis["suspicious_phrases"].extend(hits)
                total_risk += len(hits) * info["risk_weight"]

        # 推断诈骗类型（更宽松的匹配）
        fraud_type_map = {
            "冒充熟人借钱": ["借", "同学", "朋友", "亲戚", "家人", "住院", "车祸", "急用", "周转"],
            "刷单返利": ["刷单", "返利", "垫付", "佣金", "任务", "日赚", "点赞赚钱", "关注赚钱"],
            "冒充客服": ["客服", "退款", "理赔", "会员", "备用金", "百万保障", "屏幕共享"],
            "杀猪盘": ["投资", "理财", "内幕", "稳赚", "博彩", "平台", "带你赚钱"],
            "冒充公检法": ["警察", "公安", "检察院", "通缉", "安全账户", "涉嫌", "洗钱", "逮捕令"],
            "虚假贷款": ["贷款", "无抵押", "保证金", "解冻费", "低息", "秒到账", "秒批"],
            "虚假中奖": ["中奖", "恭喜", "奖金", "手续费", "领奖"],
            "钓鱼链接": ["链接", "点击", "验证", "登录", "激活", "账号异常"],
            "裸聊敲诈": ["裸聊", "私密视频", "不雅视频", "威胁", "公开"],
            "游戏交易诈骗": ["游戏", "账号", "装备", "代练", "交易"],
            "AI换脸诈骗": ["视频", "换脸", "AI", "我是本人", "你看是我", "合成"],
            "养老诈骗": ["养老", "退休", "以房养老", "保健品", "免费体检", "养老服务"],
            "虚拟货币诈骗": ["比特币", "USDT", "虚拟币", "挖矿", "交易所", "合约", "空投", "区块链"],
            "冒充领导诈骗": ["领导", "老板", "老总", "董事长", "不方便", "项目款", "私人账户"],
            "征信修复诈骗": ["征信", "洗白", "逾期", "修复", "黑名单", "信用报告"],
            "注销校园贷诈骗": ["校园贷", "注销", "学生账户", "花呗", "借呗", "京东金融"],
            "机票退改签诈骗": ["航班", "机票", "退票", "改签", "延误", "航空公司"],
            "虚假招聘诈骗": ["招聘", "押金", "培训费", "入职", "日结", "高薪", "兼职"],
            "保健品诈骗": ["保健品", "特效药", "包治", "秘方", "养生", "祖传"],
            "快递丢失理赔诈骗": ["快递", "包裹", "丢失", "赔偿", "扫码退款", "运费险"],
            "ETC诈骗": ["ETC", "高速", "禁用", "过期", "认证", "激活", "交管"],
            "医保社保诈骗": ["医保", "社保", "停用", "异常", "补贴", "医保卡", "社保卡"],
            "冒充消防武警采购诈骗": ["消防", "武警", "部队", "采购", "垫付", "军需"],
            "积分兑换诈骗": ["积分", "清零", "兑换", "现金红包", "运营商"],
            "培训退费诈骗": ["退费", "退学费", "培训", "退款群", "充值后退"],
        }

        for ftype, keywords in fraud_type_map.items():
            hits = [kw for kw in keywords if kw in text]
            if len(hits) >= 2:
                confidence = "极高" if len(hits) >= 4 else ("高" if len(hits) >= 3 else "中")
                analysis["fraud_type_hints"].append({"type": ftype, "confidence": confidence})

        # 综合风险等级
        if total_risk >= 0.5:
            analysis["risk_level"] = "极高"
        elif total_risk >= 0.3:
            analysis["risk_level"] = "高"
        elif total_risk >= 0.15:
            analysis["risk_level"] = "中"
        elif total_risk > 0:
            analysis["risk_level"] = "低"

        # 生成摘要
        parts = []
        if analysis["fraud_type_hints"]:
            types = [h["type"] for h in analysis["fraud_type_hints"]]
            parts.append(f"疑似{'/'.join(types)}")
        if analysis["suspicious_phrases"]:
            unique = list(set(analysis["suspicious_phrases"]))
            parts.append(f"检测到{len(unique)}个可疑词汇")
        if analysis["money_mentions"]:
            parts.append(f"涉及{len(analysis['money_mentions'])}处金额")
        if analysis["participants"]:
            parts.append(f"{len(analysis['participants'])}位参与者")

        analysis["summary"] = "；".join(parts) if parts else ("聊天记录" if is_chat else "图片内容")
        analysis["total_risk_score"] = round(min(total_risk, 1.0), 2)

        return analysis

    # ============================================================
    # 截图分析接口
    # ============================================================

    def analyze_screenshot(self, image_data: bytes) -> Dict[str, Any]:
        """分析截图 V3 - 完整多模态分析"""
        ocr_result = self.extract_text(image_data)

        return {
            "extracted_text": ocr_result.get("text", ""),
            "enhanced_context": ocr_result.get("enhanced_context", ""),
            "is_chat": ocr_result.get("is_chat_screenshot", False),
            "is_official_doc": ocr_result.get("is_official_document", False),
            "is_platform_ui": ocr_result.get("is_platform_ui", False),
            "image_type": ocr_result.get("image_type", "未知"),
            "analysis": ocr_result.get("chat_analysis", {}),
            "has_ocr": ocr_result.get("ocr_available", False),
            "image_info": ocr_result.get("image_info", {}),
            "visual_fraud_indicators": ocr_result.get("visual_fraud_indicators", {}),
            "combined_risk_level": ocr_result.get("combined_risk_level", "低"),
            "ocr_strategy": ocr_result.get("ocr_strategy", "未知"),
            "upscaled": ocr_result.get("upscaled", False)
        }


# 全局实例
ocr_service = OCRService()
