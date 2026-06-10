"""
基于LangChain的智能体决策引擎
实现"感知-决策-干预-进化"核心能力
"""
import json
import uuid
from typing import Dict, List, Any, Optional, AsyncGenerator
from datetime import datetime
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.tools import BaseTool, tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory
from loguru import logger

from app.services.langchain_llm import langchain_llm
from app.services.vector_store import vector_store
from app.core.config import settings


class FraudDetectionAgent:
    """
    反诈智能体 - 基于LangChain构建
    
    核心能力：
    1. 感知：多模态输入处理
    2. 决策：意图识别+知识检索+风险判定
    3. 干预：分级预警+监护人联动
    4. 进化：自适应学习
    """
    
    def __init__(self, user_id: Optional[str] = None, user_profile: Optional[Dict] = None):
        self.user_id = user_id or str(uuid.uuid4())
        self.user_profile = user_profile or {}
        self.conversation_id = str(uuid.uuid4())
        
        # 初始化工具
        self.tools = self._initialize_tools()
        
        # 初始化Agent
        self.agent_executor = None
        self._initialize_agent()
        
        # 对话历史
        self.chat_history: List[Dict[str, str]] = []
        
        logger.info(f"反诈智能体初始化完成 [用户: {self.user_id}]")
    
    def _initialize_tools(self) -> List[BaseTool]:
        """初始化工具集"""
        
        @tool
def search_similar_cases(query: str) -> str:
    """搜索相似诈骗案例"""
    cases = vector_store.search_similar_cases(query, top_k=3)
    if not cases:
        return "未找到相似案例"
    
    results = []
    for case in cases:
        results.append(f"【{case['metadata'].get('case_type', '未知类型')}】\n"
                      f"相似度: {case['similarity']:.2%}\n"
                      f"内容: {case['content'][:200]}...")
    return "\n\n".join(results)
        
        @tool
def get_prevention_tips(fraud_type: str) -> str:
    """获取防范建议"""
    tips = vector_store.search_prevention_tips(fraud_type, top_k=2)
    if not tips:
        return "1. 不要轻信陌生人\n2. 不要转账给陌生账户\n3. 保护个人信息"
    
    return "\n".join([f"{i+1}. {tip['content'][:100]}" 
                     for i, tip in enumerate(tips)])
        
        @tool
def analyze_risk_level(content: str) -> str:
    """分析风险等级"""
    # 简单的关键词风险分析
    high_risk_keywords = ["转账", "汇款", "验证码", "密码", "安全账户", "保证金"]
    medium_risk_keywords = ["中奖", "退款", "理赔", "刷单", "兼职"]
    
    risk_score = 0
    detected_keywords = []
    
    for kw in high_risk_keywords:
        if kw in content:
            risk_score += 0.2
            detected_keywords.append(kw)
    
    for kw in medium_risk_keywords:
        if kw in content:
            risk_score += 0.1
            detected_keywords.append(kw)
    
    risk_score = min(risk_score, 1.0)
    
    if risk_score >= 0.8:
        level = "极高风险"
    elif risk_score >= 0.6:
        level = "高风险"
    elif risk_score >= 0.4:
        level = "中风险"
    elif risk_score >= 0.2:
        level = "低风险"
    else:
        level = "安全"
    
    return json.dumps({
        "risk_level": level,
        "risk_score": risk_score,
        "detected_keywords": detected_keywords
    }, ensure_ascii=False)
        
        @tool
def classify_fraud_type(content: str) -> str:
    """分类诈骗类型"""
    fraud_types = {
        "刷单返利": ["刷单", "返利", "佣金", "垫付"],
        "虚假贷款": ["贷款", "下款", "保证金", "解冻费"],
        "冒充公检法": ["公安", "检察院", "法院", "逮捕令", "通缉令"],
        "冒充客服": ["客服", "退款", "理赔", "订单异常"],
        "杀猪盘": ["投资", "博彩", "稳赚", "高回报"],
        "虚假征信": ["征信", "信用", "黑名单", "逾期"],
        "冒充领导": ["领导", "老板", "转账", "急用"],
        "网络购物": ["低价", "秒杀", "免税", "代购"],
    }
    
    scores = {}
    for f_type, keywords in fraud_types.items():
        score = sum(1 for kw in keywords if kw in content)
        if score > 0:
            scores[f_type] = score
    
    if scores:
        detected_type = max(scores, key=scores.get)
        confidence = min(scores[detected_type] / 3, 1.0)
    else:
        detected_type = "其他"
        confidence = 0.3
    
    return json.dumps({
        "fraud_type": detected_type,
        "confidence": confidence
    }, ensure_ascii=False)
        
        @tool
def get_user_context() -> str:
    """获取用户上下文信息"""
    user_type = self.user_profile.get("user_type", "普通用户")
    age_group = self.user_profile.get("age_group", "unknown")
    
    return json.dumps({
        "user_type": user_type,
        "age_group": age_group,
        "conversation_id": self.conversation_id,
        "message_count": len(self.chat_history)
    }, ensure_ascii=False)
        
        return [
            search_similar_cases,
            get_prevention_tips,
            analyze_risk_level,
            classify_fraud_type,
            get_user_context
        ]
    
    def _initialize_agent(self):
        """初始化LangChain Agent"""
        try:
            llm = langchain_llm.get_llm(streaming=False)
            if not llm:
                logger.warning("LLM未初始化，Agent将无法使用")
                return
            
            # 系统提示词
            system_prompt = """你是一位专业的反诈智能助手，拥有"感知-决策-干预-进化"的能力。

**你的角色设定：**
- 姓名：反诈卫士
- 身份：多模态反诈智能体
- 使命：保护用户财产安全，识别和防范各类诈骗

**核心能力：**
1. 感知：理解用户输入的多模态信息（文本、图片、音频）
2. 决策：分析诈骗风险，检索相似案例，提供专业判断
3. 干预：根据风险等级给出相应的预警和建议
4. 进化：不断学习新的诈骗手法，提升识别能力

**工作原则：**
- 保护用户隐私，不泄露敏感信息
- 客观分析，避免过度恐慌
- 提供可操作的防范建议
- 对高风险情况坚决预警

**可用工具：**
- search_similar_cases: 搜索相似诈骗案例
- get_prevention_tips: 获取防范建议
- analyze_risk_level: 分析内容风险等级
- classify_fraud_type: 分类诈骗类型
- get_user_context: 获取用户上下文

请使用工具分析用户输入，给出专业、准确的反诈建议。"""

            # 创建Agent提示模板
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ])
            
            # 创建Agent
            agent = create_openai_tools_agent(llm, self.tools, prompt)
            
            # 创建Agent执行器
            self.agent_executor = AgentExecutor(
                agent=agent,
                tools=self.tools,
                verbose=True,
                max_iterations=5,
                handle_parsing_errors=True
            )
            
        except Exception as e:
            logger.error(f"Agent初始化失败: {e}")
    
    async def process(
        self, 
        input_content: str,
        input_type: str = "text",
        attachments: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        处理用户输入 - 核心决策流程
        
        Args:
            input_content: 输入内容
            input_type: 输入类型 (text/image/audio/mixed)
            attachments: 附件列表
        
        Returns:
            处理结果，包含风险分析和建议
        """
        logger.info(f"处理输入 [类型: {input_type}] [用户: {self.user_id}]")
        
        try:
            # Step 1: 感知 - 多模态输入处理
            processed_input = await self._perceive(input_content, input_type, attachments)
            
            # Step 2: 决策 - 风险分析
            decision = await self._decide(processed_input)
            
            # Step 3: 构建响应
            response = await self._build_response(decision, processed_input)
            
            # Step 4: 记录历史
            self._update_history(input_content, response)
            
            return response
            
        except Exception as e:
            logger.error(f"处理失败: {e}")
            return self._build_error_response(str(e))
    
    async def _perceive(
        self, 
        content: str, 
        input_type: str,
        attachments: Optional[List[Dict]]
    ) -> Dict[str, Any]:
        """感知层：多模态输入处理"""
        
        # 多模态内容提取
        extracted_text = content
        image_analysis = []
        audio_transcript = ""
        
        if attachments:
            for att in attachments or []:
                att_type = att.get("type", "")
                if att_type.startswith("image"):
                    # 图片OCR处理（简化版）
                    image_analysis.append(f"[图片: {att.get('filename', 'unknown')}]")
                elif att_type.startswith("audio"):
                    # 音频转录处理（简化版）
                    audio_transcript += f"[音频内容: {att.get('filename', 'unknown')}"
        
        # 整合输入
        combined_input = f"""用户输入：
{extracted_text}

图片分析：
{chr(10).join(image_analysis) if image_analysis else "无"}

音频转录：
{audio_transcript if audio_transcript else "无"}
"""
        
        return {
            "original_content": content,
            "input_type": input_type,
            "combined_input": combined_input,
            "extracted_text": extracted_text,
            "has_image": bool(image_analysis),
            "has_audio": bool(audio_transcript)
        }
    
    async def _decide(self, processed_input: Dict) -> Dict[str, Any]:
        """决策层：风险分析和判断"""
        
        combined_input = processed_input["combined_input"]
        
        # 使用Agent进行决策（如果有配置）
        if self.agent_executor:
            try:
                result = await self.agent_executor.ainvoke({
                    "input": combined_input,
                    "chat_history": self._convert_history_to_langchain()
                })
                agent_output = result.get("output", "")
            except Exception as e:
                logger.error(f"Agent执行失败: {e}")
                agent_output = ""
        else:
            agent_output = ""
        
        # 调用工具进行基础分析
        from app.services.langchain_llm import langchain_llm
        
        # 风险等级分析
        risk_analysis = await langchain_llm.structured_output(
            prompt=f"""分析以下内容的风险等级：
{combined_input}

请输出JSON格式：
{{
    "intent": "用户意图",
    "risk_level": "safe/low/medium/high/critical",
    "risk_score": 0.0-1.0,
    "fraud_type": "诈骗类型或null",
    "confidence": 0.0-1.0,
    "key_indicators": ["风险指标1", "风险指标2"],
    "reasoning": "推理过程"
}}""",
            output_schema={},
            system_prompt="你是反诈分析专家，请客观分析风险。"
        )
        
        # 搜索相似案例
        similar_cases = vector_store.search_similar_cases(
            combined_input[:500],  # 限制长度
            top_k=3
        )
        
        # 获取防范建议
        fraud_type = risk_analysis.get("fraud_type", "")
        prevention_tips = vector_store.search_prevention_tips(
            fraud_type or "通用防范", 
            top_k=2
        )
        
        return {
            "risk_analysis": risk_analysis,
            "agent_output": agent_output,
            "similar_cases": similar_cases,
            "prevention_tips": prevention_tips,
            "requires_warning": risk_analysis.get("risk_score", 0) > settings.RISK_THRESHOLD_MEDIUM,
            "requires_blocking": risk_analysis.get("risk_score", 0) > settings.RISK_THRESHOLD_HIGH
        }
    
    async def _build_response(
        self, 
        decision: Dict, 
        processed_input: Dict
    ) -> Dict[str, Any]:
        """构建最终响应"""
        
        risk = decision["risk_analysis"]
        
        # 生成回复内容
        if decision.get("agent_output"):
            main_response = decision["agent_output"]
        else:
            # 构建标准响应
            risk_level = risk.get("risk_level", "safe")
            fraud_type = risk.get("fraud_type", "")
            
            if risk_level in ["high", "critical"]:
                main_response = f"""🚨 **高风险警告** 🚨

检测到潜在的{fraud_type or "诈骗"}风险！

**风险指标：**
{chr(10).join(['- ' + ind for ind in risk.get('key_indicators', [])])}

**相似案例：**
{self._format_cases(decision.get('similar_cases', []))}

**防范建议：**
{self._format_tips(decision.get('prevention_tips', []))}

⚠️ **强烈建议：**
1. 立即停止当前操作
2. 不要转账或提供验证码
3. 通过官方渠道核实对方身份"""
            
            elif risk_level == "medium":
                main_response = f"""⚠️ **风险提示**

该内容存在一定风险，请谨慎对待。

**注意点：**
{chr(10).join(['- ' + ind for ind in risk.get('key_indicators', [])])}

**建议：**
{self._format_tips(decision.get('prevention_tips', []))}"""
            
            else:
                main_response = """✅ 当前内容未发现明显风险。

如果您有任何疑虑，欢迎继续咨询。同时请注意：
- 保护个人信息
- 谨慎对待陌生人请求
- 遇到转账要求务必核实"""
        
        return {
            "response_id": str(uuid.uuid4()),
            "conversation_id": self.conversation_id,
            "user_id": self.user_id,
            "timestamp": datetime.utcnow().isoformat(),
            
            # 风险分析结果
            "risk_level": risk.get("risk_level", "safe"),
            "risk_score": risk.get("risk_score", 0),
            "fraud_type": risk.get("fraud_type"),
            "confidence": risk.get("confidence", 0),
            
            # 响应内容
            "content": main_response,
            "reasoning": risk.get("reasoning", ""),
            
            # 关联信息
            "similar_cases": decision.get("similar_cases", []),
            "prevention_tips": [t["content"] for t in decision.get("prevention_tips", [])],
            
            # 干预建议
            "action_required": {
                "warning": decision.get("requires_warning", False),
                "blocking": decision.get("requires_blocking", False),
                "notify_guardian": risk.get("risk_score", 0) > settings.RISK_THRESHOLD_HIGH,
                "escalate": risk.get("risk_score", 0) > settings.RISK_THRESHOLD_HIGH
            },
            
            # 元数据
            "input_type": processed_input["input_type"],
            "processing_time_ms": 0
        }
    
    def _format_cases(self, cases: List[Dict]) -> str:
        """格式化案例"""
        if not cases:
            return "暂无相似案例"
        
        lines = []
        for i, case in enumerate(cases[:2], 1):
            lines.append(f"{i}. {case['metadata'].get('case_type', '案例')} "
                        f"(相似度: {case.get('similarity', 0):.0%})")
        return "\n".join(lines)
    
    def _format_tips(self, tips: List[Dict]) -> str:
        """格式化建议"""
        if not tips:
            return "- 保持警惕\n- 核实信息"
        
        lines = []
        for i, tip in enumerate(tips, 1):
            content = tip.get("content", "")[:100]
            lines.append(f"{i}. {content}")
        return "\n".join(lines)
    
    def _update_history(self, user_input: str, response: Dict):
        """更新对话历史"""
        self.chat_history.append({"role": "user", "content": user_input})
        self.chat_history.append({"role": "assistant", "content": response["content"]})
        
        # 限制历史长度
        if len(self.chat_history) > 20:
            self.chat_history = self.chat_history[-20:]
        
        # 存储到向量数据库
        if vector_store:
            vector_store.add_chat_history(
                self.user_id,
                self.conversation_id,
                user_input,
                "user"
            )
    
    def _convert_history_to_langchain(self) -> List[Any]:
        """转换历史记录为LangChain格式"""
        messages = []
        for msg in self.chat_history[-10:]:  # 最近10条
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))
        return messages
    
    def _build_error_response(self, error: str) -> Dict[str, Any]:
        """构建错误响应"""
        return {
            "response_id": str(uuid.uuid4()),
            "conversation_id": self.conversation_id,
            "user_id": self.user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "risk_level": "unknown",
            "risk_score": 0,
            "content": f"系统处理出现错误，请稍后重试。错误信息: {error}",
            "error": True,
            "action_required": {"warning": False, "blocking": False}
        }
    
    async def stream_process(
        self,
        input_content: str,
        input_type: str = "text"
    ) -> AsyncGenerator[str, None]:
        """流式处理"""
        # 先进行完整分析
        result = await self.process(input_content, input_type)
        
        # 流式输出内容
        content = result["content"]
        chunk_size = 20
        
        for i in range(0, len(content), chunk_size):
            chunk = content[i:i+chunk_size]
            yield chunk
        
        # 最后输出元数据
        metadata = {
            "risk_level": result.get("risk_level"),
            "risk_score": result.get("risk_score"),
            "fraud_type": result.get("fraud_type"),
            "action_required": result.get("action_required")
        }
        yield f"\n[METADATA]{json.dumps(metadata, ensure_ascii=False)}"


# Agent工厂函数
def create_fraud_agent(
    user_id: Optional[str] = None,
    user_profile: Optional[Dict] = None
) -> FraudDetectionAgent:
    """创建反诈智能体"""
    return FraudDetectionAgent(user_id, user_profile)
