"""
工具函数
"""
import re
import json
import hashlib
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional


def generate_uuid() -> str:
    """生成UUID"""
    return str(uuid.uuid4())


def hash_content(content: str) -> str:
    """内容哈希"""
    return hashlib.md5(content.encode()).hexdigest()


def sanitize_text(text: str) -> str:
    """清理文本"""
    # 去除多余空白
    text = " ".join(text.split())
    # 去除特殊字符
    text = text.replace("\u200b", "").replace("\ufeff", "")
    return text.strip()


def extract_phone_numbers(text: str) -> List[str]:
    """提取手机号"""
    pattern = r'1[3-9]\d{9}'
    return re.findall(pattern, text)


def extract_urls(text: str) -> List[str]:
    """提取URL"""
    pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(pattern, text)


def mask_sensitive_info(text: str) -> str:
    """脱敏敏感信息"""
    # 手机号脱敏
    text = re.sub(r'(1[3-9]\d)(\d{4})(\d{4})', r'\1****\3', text)
    # 身份证号脱敏
    text = re.sub(r'(\d{6})(\d{8})(\d{4})', r'\1********\3', text)
    # 银行卡号脱敏
    text = re.sub(r'(\d{4})(\d{8,})(\d{4})', r'\1************\3', text)
    return text


def format_datetime(dt: datetime) -> str:
    """格式化日期时间"""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def parse_datetime(dt_str: str) -> Optional[datetime]:
    """解析日期时间"""
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d"
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue
    
    return None


def truncate_text(text: str, max_length: int = 100) -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def safe_json_loads(text: str, default: Any = None) -> Any:
    """安全的JSON解析"""
    try:
        return json.loads(text)
    except:
        return default


def calculate_risk_score(indicators: List[str]) -> float:
    """
    基于风险指标计算风险分数
    
    这是一个简化的计算，实际应该使用更复杂的算法
    """
    risk_weights = {
        # 资金操作类（高风险）
        "转账": 0.30,
        "汇款": 0.30,
        "打款": 0.28,
        "打钱": 0.30,
        "付款": 0.20,
        # 敏感信息类
        "验证码": 0.30,
        "密码": 0.28,
        "银行卡": 0.25,
        "银行卡号": 0.28,
        "身份证": 0.22,
        # 冒充公检法类（极高风险）
        "安全账户": 0.40,
        "安全帐户": 0.40,
        "通缉令": 0.38,
        "逮捕令": 0.38,
        "涉嫌洗钱": 0.35,
        "涉嫌犯罪": 0.35,
        "公检法": 0.32,
        "警察": 0.22,
        "公安": 0.25,
        "检察院": 0.25,
        "法院": 0.22,
        "逮捕": 0.28,
        "通缉": 0.28,
        # 费用诈骗类
        "保证金": 0.28,
        "解冻费": 0.28,
        "包装费": 0.25,
        "手续费": 0.18,
        "押金": 0.20,
        "培训费": 0.18,
        "入职费": 0.20,
        "服装费": 0.15,
        # 刷单/返利类
        "刷单": 0.25,
        "返利": 0.20,
        "佣金": 0.18,
        "垫付": 0.25,
        "日赚": 0.22,
        "日结": 0.18,
        # 投资/理财类
        "投资": 0.15,
        "理财": 0.15,
        "收益": 0.12,
        "内幕": 0.25,
        "稳赚": 0.28,
        "博彩": 0.25,
        "投注": 0.22,
        "挖矿": 0.20,
        "比特币": 0.18,
        "虚拟币": 0.20,
        "USDT": 0.22,
        # 冒充客服类
        "客服": 0.10,
        "退款": 0.12,
        "理赔": 0.15,
        "屏幕共享": 0.30,
        "备用金": 0.20,
        "百万保障": 0.22,
        # 冒充熟人/领导类
        "借我": 0.15,
        "老同学": 0.12,
        "我是老板": 0.22,
        "我是领导": 0.22,
        # 养老/保健品
        "养老": 0.18,
        "保健品": 0.18,
        "包治": 0.22,
        "以房养老": 0.28,
        # 校园贷/征信
        "校园贷": 0.22,
        "征信": 0.18,
        "注销账户": 0.22,
        # 出行类
        "航班取消": 0.20,
        "改签": 0.15,
        "ETC过期": 0.22,
        # 快递
        "快递丢失": 0.18,
        # 医保社保
        "医保停用": 0.22,
        "社保异常": 0.22,
        # 积分兑换
        "积分清零": 0.18,
        # 裸聊/色情
        "裸聊": 0.30,
        "私密视频": 0.28,
        "不雅视频": 0.28,
        # 心理操控类
        "保密": 0.12,
        "不要告诉": 0.15,
        "限时": 0.10,
        "赶快": 0.10,
        "马上": 0.08,
        # 诱导操作类
        "下载APP": 0.18,
        "扫码": 0.15,
        "加我微信": 0.15,
        "加我QQ": 0.18,
        "点击链接": 0.18,
        # AI换脸
        "换脸": 0.25,
        "AI视频": 0.25,
        "我是本人": 0.20,
        # 招聘
        "月入过万": 0.18,
        "零经验": 0.12,
        "在家办公": 0.10,
        # 军警采购
        "部队采购": 0.22,
        "消防采购": 0.22,
        # 退费
        "退学费": 0.18,
        "退费": 0.12,
        # 中奖
        "中奖": 0.20,
        "恭喜": 0.08,
        # 贷款
        "贷款": 0.15,
        "无抵押": 0.20,
        "低利息": 0.18,
        "秒到账": 0.22,
    }
    
    total_weight = 0
    for indicator in indicators:
        for keyword, weight in risk_weights.items():
            if keyword in indicator:
                total_weight += weight
                break
    
    # 归一化到0-1
    return min(total_weight, 1.0)


def get_risk_level(score: float) -> str:
    """根据分数获取风险等级"""
    if score >= 0.8:
        return "critical"
    elif score >= 0.6:
        return "high"
    elif score >= 0.4:
        return "medium"
    elif score >= 0.2:
        return "low"
    return "safe"


def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """合并两个字典"""
    result = dict1.copy()
    result.update(dict2)
    return result


def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """将列表分块"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def is_valid_phone(phone: str) -> bool:
    """验证手机号格式"""
    pattern = r'^1[3-9]\d{9}$'
    return bool(re.match(pattern, phone))


def is_valid_email(email: str) -> bool:
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))
