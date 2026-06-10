"""
LangChain LLM Service - With Fallback
"""
import os
from typing import List, Dict, Any, Optional, AsyncGenerator
from loguru import logger

# Try to import LangChain
try:
    from langchain_openai import ChatOpenAI, OpenAIEmbeddings
    from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logger.warning("LangChain not available - using fallback mode")

from app.core.config import settings


class LangChainLLMService:
    """LangChain LLM Service with fallback"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self.llm = None
        self.llm_non_stream = None
        self.embeddings = None
        self._initialized = True
    
    def initialize(self):
        """Initialize LLM with robust error handling"""
        if not LANGCHAIN_AVAILABLE:
            logger.warning("LangChain not installed - using mock mode")
            return

        try:
            api_key = settings.MOONSHOT_API_KEY or settings.OPENAI_API_KEY
            base_url = settings.MOONSHOT_API_BASE or settings.OPENAI_API_BASE

            if not api_key or not api_key.strip():
                logger.warning("No API key configured - using mock mode")
                return

            logger.info(f"Initializing LLM: model={settings.MOONSHOT_MODEL}, base_url={base_url}")

            llm_kwargs = {
                "model": settings.MOONSHOT_MODEL,
                "api_key": api_key,
                "base_url": base_url,
                "temperature": 0.3,
                "max_tokens": 2000,
                "request_timeout": 30,
            }

            self.llm = ChatOpenAI(streaming=True, **llm_kwargs)
            self.llm_non_stream = ChatOpenAI(streaming=False, **llm_kwargs)

            logger.info("LangChain LLM initialized successfully")

        except Exception as e:
            logger.error(f"LLM init failed: {e}")
            logger.warning("Falling back to mock mode - rule-based analysis will be used for detection")
    
    async def chat(self, messages: List[Dict[str, str]], system_prompt: Optional[str] = None, temperature: float = 0.3) -> str:
        """Chat with LLM"""
        if not self.llm_non_stream or not LANGCHAIN_AVAILABLE:
            return self._mock_response(messages)
        
        try:
            lc_messages = []
            if system_prompt:
                lc_messages.append(SystemMessage(content=system_prompt))
            
            for msg in messages:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                if role == "system":
                    lc_messages.append(SystemMessage(content=content))
                elif role == "user":
                    lc_messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    lc_messages.append(AIMessage(content=content))
            
            response = await self.llm_non_stream.ainvoke(lc_messages)
            return response.content
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return self._mock_response(messages)
    
    def _mock_response(self, messages: List[Dict[str, str]]) -> str:
        """Mock response when LLM unavailable - provides helpful Chinese responses"""
        last_msg = messages[-1].get("content", "") if messages else ""

        # 检测类请求 - 返回JSON格式（保留兼容性）
        if any(kw in last_msg for kw in ["分析", "诈骗", "is_fraud", "indicators"]):
            return '{"marker": "MOCK_RESPONSE", "note": "系统降级模式"}'

        # 问答类请求 - 根据关键词返回针对性中文回答
        if "杀猪盘" in last_msg or "感情" in last_msg:
            return "🔪 杀猪盘是一种感情投资诈骗。诈骗者在社交平台与受害人建立感情，获取信任后推荐虚假投资平台，骗取大额资金后失联。防范：网上交友要谨慎，不轻信稳赚不赔的投资，投资要去正规平台，涉及转账立即警惕。"

        if "刷单" in last_msg or "返利" in last_msg:
            return "📱 刷单返利是常见诈骗。诈骗者以高额返利为诱饵，先让受害人垫付小额本金并返还建立信任，随后要求更大额垫付，以各种理由拒绝返还。刷单本身违法，先垫付后返利的都是诈骗。"

        if "客服" in last_msg or "退款" in last_msg:
            return "📞 冒充客服诈骗的套路：冒充电商平台客服，谎称商品问题要退款或误开会员需取消，诱导屏幕共享或转账。防范：客服不会要求屏幕共享，退款不需要转账，有疑问去官方APP核实。"

        if "公检法" in last_msg or "警察" in last_msg:
            return "⚖️ 冒充公检法诈骗：诈骗者冒充公安、检察院人员，谎称受害人涉嫌犯罪，利用恐惧心理要求转账到所谓安全账户。真正的公检法不会通过电话办案，更不存在安全账户。"

        if "贷款" in last_msg or "借钱" in last_msg:
            return "💰 虚假贷款诈骗：以无抵押、低利息为诱饵，以保证金、解冻费、包装费等名目骗取转账。正规贷款不需要先交任何费用。"

        if any(kw in last_msg for kw in ["怎么办", "被骗", "求助"]):
            return "😢 如果已经被骗，请立即：1. 拨打110报警 2. 拨打96110反诈专线 3. 保存聊天记录和转账凭证 4. 联系银行冻结账户。不要相信黑客追回等二次诈骗。"

        # 默认回答
        return "您好！我是AI反诈助手，专门帮助您识别和防范电信诈骗。\n\n我可以帮您：\n🔍 使用「风险检测」分析可疑内容\n💬 询问具体诈骗类型（如：什么是杀猪盘？）\n🛡️ 了解防范技巧和应对方法\n\n请问有什么可以帮助您的？\n📞 遇到紧急情况请拨打：110 或 96110"


langchain_llm = LangChainLLMService()
