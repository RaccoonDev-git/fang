"""
基于LangChain的RAG（检索增强生成）服务
实现知识库检索和上下文增强生成
"""
import os
from typing import List, Dict, Any, Optional
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import RetrievalQA, ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
from loguru import logger

from app.services.langchain_llm import langchain_llm
from app.core.config import settings


class RAGService:
    """
    检索增强生成服务
    
    功能：
    1. 文档加载和向量化
    2. 语义检索
    3. 上下文增强生成
    4. 多轮对话RAG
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
        
        self.vector_stores: Dict[str, Chroma] = {}
        self.retrievers: Dict[str, BaseRetriever] = {}
        self._initialized = True
    
    def initialize(self):
        """初始化RAG服务"""
        try:
            embeddings = langchain_llm.get_embeddings()
            if not embeddings:
                logger.warning("嵌入模型未初始化")
                return
            
            # 初始化各个知识库
            kb_names = ["fraud_cases", "prevention_knowledge", "laws_regulations"]
            
            for kb_name in kb_names:
                persist_dir = os.path.join(settings.VECTOR_DB_PATH, kb_name)
                os.makedirs(persist_dir, exist_ok=True)
                
                try:
                    vector_store = Chroma(
                        collection_name=kb_name,
                        embedding_function=embeddings,
                        persist_directory=persist_dir
                    )
                    self.vector_stores[kb_name] = vector_store
                    
                    # 创建检索器
                    retriever = vector_store.as_retriever(
                        search_type="similarity_score_threshold",
                        search_kwargs={
                            "k": settings.TOP_K,
                            "score_threshold": 0.5
                        }
                    )
                    self.retrievers[kb_name] = retriever
                    
                    logger.info(f"知识库 '{kb_name}' 初始化完成")
                    
                except Exception as e:
                    logger.error(f"知识库 '{kb_name}' 初始化失败: {e}")
            
        except Exception as e:
            logger.error(f"RAG服务初始化失败: {e}")
            raise
    
    async def add_documents(
        self,
        kb_name: str,
        documents: List[Document],
        chunk_size: int = None
    ) -> List[str]:
        """
        添加文档到知识库
        
        Args:
            kb_name: 知识库名称
            documents: 文档列表
            chunk_size: 分块大小
        
        Returns:
            文档ID列表
        """
        if kb_name not in self.vector_stores:
            logger.error(f"知识库 '{kb_name}' 不存在")
            return []
        
        try:
            vector_store = self.vector_stores[kb_name]
            
            # 添加文档
            doc_ids = await vector_store.aadd_documents(documents)
            
            logger.info(f"向知识库 '{kb_name}' 添加了 {len(documents)} 个文档")
            return doc_ids
            
        except Exception as e:
            logger.error(f"添加文档失败: {e}")
            return []
    
    async def search(
        self,
        query: str,
        kb_name: str = "fraud_cases",
        top_k: int = None,
        filter_dict: Optional[Dict] = None
    ) -> List[Document]:
        """
        搜索知识库
        
        Args:
            query: 查询文本
            kb_name: 知识库名称
            top_k: 返回数量
            filter_dict: 过滤条件
        
        Returns:
            文档列表
        """
        if kb_name not in self.retrievers:
            logger.error(f"检索器 '{kb_name}' 不存在")
            return []
        
        try:
            retriever = self.retrievers[kb_name]
            
            # 更新检索参数
            if top_k:
                retriever.search_kwargs["k"] = top_k
            
            # 执行检索
            docs = await retriever.ainvoke(query)
            
            return docs
            
        except Exception as e:
            logger.error(f"检索失败: {e}")
            return []
    
    async def multi_source_search(
        self,
        query: str,
        top_k: int = 3
    ) -> Dict[str, List[Document]]:
        """
        多知识源联合检索
        
        Args:
            query: 查询文本
            top_k: 每个源的返回数量
        
        Returns:
            按知识源分组的文档
        """
        results = {}
        
        for kb_name in self.retrievers.keys():
            docs = await self.search(query, kb_name, top_k)
            results[kb_name] = docs
        
        return results
    
    async def generate_with_rag(
        self,
        query: str,
        kb_names: List[str] = None,
        system_prompt: str = None
    ) -> Dict[str, Any]:
        """
        使用RAG生成回答
        
        Args:
            query: 查询
            kb_names: 知识库列表（None表示使用所有）
            system_prompt: 系统提示
        
        Returns:
            包含生成结果和引用来源的字典
        """
        try:
            # 检索相关文档
            sources = []
            contexts = []
            
            kbs = kb_names or list(self.retrievers.keys())
            
            for kb_name in kbs:
                docs = await self.search(query, kb_name, top_k=2)
                for doc in docs:
                    contexts.append(doc.page_content)
                    sources.append({
                        "source": kb_name,
                        "title": doc.metadata.get("title", ""),
                        "type": doc.metadata.get("type", ""),
                        "content": doc.page_content[:200]
                    })
            
            # 构建上下文
            context_text = "\n\n".join([
                f"[文档 {i+1}]\n{ctx}" 
                for i, ctx in enumerate(contexts[:5])
            ])
            
            # 构建提示
            prompt_template = """基于以下参考文档回答问题：

{context}

问题：{question}

请根据参考文档提供准确、有帮助的回答。如果参考文档不足以回答问题，请说明。
"""
            
            prompt = ChatPromptTemplate.from_template(prompt_template)
            
            # 生成回答
            messages = prompt.format_messages(
                context=context_text,
                question=query
            )
            
            response = await langchain_llm.chat(
                messages=[{"role": "user", "content": str(messages[0].content)}],
                system_prompt=system_prompt or "你是专业的反诈助手。"
            )
            
            return {
                "answer": response,
                "sources": sources,
                "context_used": len(contexts)
            }
            
        except Exception as e:
            logger.error(f"RAG生成失败: {e}")
            return {
                "answer": "检索失败，请稍后重试。",
                "sources": [],
                "context_used": 0,
                "error": str(e)
            }
    
    async def create_qa_chain(
        self,
        kb_name: str = "fraud_cases",
        return_source: bool = True
    ):
        """
        创建问答链
        
        Args:
            kb_name: 知识库名称
            return_source: 是否返回来源
        """
        if kb_name not in self.vector_stores:
            return None
        
        try:
            llm = langchain_llm.get_llm(streaming=False)
            if not llm:
                return None
            
            vector_store = self.vector_stores[kb_name]
            
            # 创建QA链
            qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=vector_store.as_retriever(
                    search_kwargs={"k": settings.TOP_K}
                ),
                return_source_documents=return_source
            )
            
            return qa_chain
            
        except Exception as e:
            logger.error(f"创建QA链失败: {e}")
            return None
    
    async def conversational_rag(
        self,
        query: str,
        chat_history: List[tuple],
        kb_name: str = "fraud_cases"
    ) -> Dict[str, Any]:
        """
        对话式RAG
        
        Args:
            query: 当前查询
            chat_history: 历史对话 [(human, ai), ...]
            kb_name: 知识库名称
        """
        try:
            if kb_name not in self.vector_stores:
                return {"answer": "知识库不可用", "sources": []}
            
            llm = langchain_llm.get_llm(streaming=False)
            if not llm:
                return {"answer": "模型未初始化", "sources": []}
            
            vector_store = self.vector_stores[kb_name]
            
            # 创建对话链
            chain = ConversationalRetrievalChain.from_llm(
                llm=llm,
                retriever=vector_store.as_retriever(),
                return_source_documents=True
            )
            
            # 执行查询
            result = await chain.ainvoke({
                "question": query,
                "chat_history": chat_history
            })
            
            return {
                "answer": result.get("answer", ""),
                "sources": [
                    {
                        "content": doc.page_content[:200],
                        "metadata": doc.metadata
                    }
                    for doc in result.get("source_documents", [])
                ]
            }
            
        except Exception as e:
            logger.error(f"对话式RAG失败: {e}")
            return {"answer": f"处理失败: {str(e)}", "sources": []}
    
    def get_knowledge_base_stats(self) -> Dict[str, Any]:
        """获取知识库统计"""
        stats = {}
        for kb_name, vector_store in self.vector_stores.items():
            try:
                count = vector_store._collection.count()
                stats[kb_name] = {"document_count": count}
            except Exception as e:
                stats[kb_name] = {"error": str(e)}
        return stats
    
    async def delete_document(self, kb_name: str, doc_id: str) -> bool:
        """删除文档"""
        try:
            if kb_name in self.vector_stores:
                vector_store = self.vector_stores[kb_name]
                await vector_store.adelete([doc_id])
                return True
            return False
        except Exception as e:
            logger.error(f"删除文档失败: {e}")
            return False
    
    async def persist(self):
        """持久化知识库"""
        try:
            for kb_name, vector_store in self.vector_stores.items():
                # Chroma会自动持久化
                pass
            logger.info("知识库已持久化")
        except Exception as e:
            logger.error(f"持久化失败: {e}")


# 全局RAG服务实例
rag_service = RAGService()
