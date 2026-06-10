"""
知识库API路由 - 基于LangChain RAG
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from langchain_core.documents import Document

from app.services.rag_service import rag_service
from app.services.vector_store import vector_store


router = APIRouter()


class KnowledgeBaseRequest(BaseModel):
    """知识库请求"""
    category: str = Field(..., description="知识分类")
    title: str = Field(..., description="标题")
    content: str = Field(..., description="内容")
    tags: Optional[List[str]] = Field(None, description="标签")
    source: Optional[str] = Field(None, description="来源")


class KnowledgeBaseResponse(BaseModel):
    """知识库响应"""
    code: int = 200
    message: str = "success"
    data: Any


class SearchRequest(BaseModel):
    """搜索请求"""
    query: str = Field(..., description="搜索关键词")
    kb_names: Optional[List[str]] = Field(None, description="知识库列表")
    top_k: int = Field(5, description="返回数量")


@router.post("/knowledge/add", response_model=KnowledgeBaseResponse)
async def add_knowledge(request: KnowledgeBaseRequest):
    """
    添加知识到知识库
    """
    try:
        # 创建Document
        doc = Document(
            page_content=request.content,
            metadata={
                "category": request.category,
                "title": request.title,
                "tags": request.tags or [],
                "source": request.source,
                "created_at": datetime.utcnow().isoformat()
            }
        )
        
        # 添加到RAG服务
        doc_ids = await rag_service.add_documents(
            kb_name="prevention_knowledge",
            documents=[doc]
        )
        
        # 同时添加到向量存储服务
        vector_store.add_prevention_knowledge(
            category=request.category,
            title=request.title,
            content=request.content,
            tags=request.tags
        )
        
        return KnowledgeBaseResponse(data={
            "doc_id": doc_ids[0] if doc_ids else None,
            "title": request.title,
            "category": request.category
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/knowledge/search", response_model=KnowledgeBaseResponse)
async def search_knowledge(request: SearchRequest):
    """
    搜索知识库
    
    基于LangChain RAG进行语义检索
    """
    try:
        # 使用RAG服务搜索
        results = await rag_service.multi_source_search(
            query=request.query,
            top_k=request.top_k
        )
        
        # 格式化结果
        formatted_results = []
        for kb_name, docs in results.items():
            for doc in docs:
                formatted_results.append({
                    "source": kb_name,
                    "title": doc.metadata.get("title", ""),
                    "category": doc.metadata.get("category", ""),
                    "content": doc.page_content[:500],
                    "metadata": doc.metadata
                })
        
        # 按相关性排序
        formatted_results.sort(
            key=lambda x: x.get("metadata", {}).get("score", 0),
            reverse=True
        )
        
        return KnowledgeBaseResponse(data={
            "query": request.query,
            "total": len(formatted_results),
            "results": formatted_results[:request.top_k]
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/knowledge/rag-query", response_model=KnowledgeBaseResponse)
async def rag_query(request: SearchRequest):
    """
    RAG查询 - 检索增强生成
    
    结合检索和LLM生成回答
    """
    try:
        result = await rag_service.generate_with_rag(
            query=request.query,
            kb_names=request.kb_names,
            system_prompt="你是反诈知识专家，请基于参考资料回答用户问题。"
        )
        
        return KnowledgeBaseResponse(data=result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/knowledge/cases")
async def get_fraud_cases(
    case_type: Optional[str] = Query(None, description="案例类型"),
    keyword: Optional[str] = Query(None, description="关键词"),
    limit: int = Query(10, description="返回数量")
):
    """
    获取诈骗案例
    """
    try:
        if keyword:
            # 搜索案例
            cases = vector_store.search_similar_cases(keyword, top_k=limit)
            return KnowledgeBaseResponse(data={
                "cases": cases
            })
        
        # 返回示例案例
        sample_cases = [
            {
                "id": "case_001",
                "type": "刷单返利",
                "title": "网络刷单被骗案",
                "summary": "受害人被拉入刷单群，前期小额返利后，大额投入无法提现。",
                "amount": 50000,
                "key_points": ["先让你垫付", "小额返利骗取信任", "大额无法提现"]
            },
            {
                "id": "case_002",
                "type": "虚假贷款",
                "title": "网络贷款诈骗案",
                "summary": "受害人下载贷款APP，被以保证金、解冻费等名义多次转账。",
                "amount": 20000,
                "key_points": ["先收费后放款", "各种理由要求转账", "虚假APP"]
            },
            {
                "id": "case_003",
                "type": "冒充公检法",
                "title": "冒充警察诈骗案",
                "summary": "受害人接到自称警察电话，被以涉嫌洗钱为由要求转账到安全账户。",
                "amount": 100000,
                "key_points": ["冒充公检法", "发送通缉令", "要求转账到安全账户"]
            }
        ]
        
        if case_type:
            sample_cases = [c for c in sample_cases if c["type"] == case_type]
        
        return KnowledgeBaseResponse(data={
            "total": len(sample_cases),
            "cases": sample_cases[:limit]
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/knowledge/prevention-tips")
async def get_prevention_tips(
    category: Optional[str] = Query(None, description="分类"),
    fraud_type: Optional[str] = Query(None, description="诈骗类型")
):
    """
    获取防范建议
    """
    try:
        query = fraud_type or category or "通用防范"
        tips = vector_store.search_prevention_tips(query, top_k=5)
        
        if not tips:
            # 返回默认建议
            tips = [
                {
                    "id": "tip_001",
                    "title": "三不一多",
                    "content": "未知链接不点击、陌生来电不轻信、个人信息不透露、转账汇款多核实"
                },
                {
                    "id": "tip_002",
                    "title": "六个一律",
                    "content": "谈到银行卡一律挂掉；谈到中奖一律挂掉；谈到公检法一律挂掉；短信让点链接一律删掉；微信不认识的人发链接一律不点；提到安全账户一律是诈骗"
                },
                {
                    "id": "tip_003",
                    "title": "八个凡是",
                    "content": "凡是自称公检法要求汇款的；凡是叫你汇款到安全账户的；凡是通知中奖领奖要先交钱的；凡是通知家属出事要汇款的；凡是在电话中索要银行卡信息的；凡是让你开通网银接受检查的；凡是自称领导要求打款的；凡是陌生网站要登记银行卡的——都是诈骗！"
                }
            ]
        else:
            tips = [
                {
                    "id": f"tip_{i}",
                    "title": t["metadata"].get("title", "防范建议"),
                    "content": t["content"]
                }
                for i, t in enumerate(tips)
            ]
        
        return KnowledgeBaseResponse(data={
            "total": len(tips),
            "tips": tips
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/knowledge/laws")
async def get_laws_regulations():
    """
    获取相关法律法规
    """
    laws = [
        {
            "id": "law_001",
            "title": "中华人民共和国反电信网络诈骗法",
            "publish_date": "2022-09-02",
            "effective_date": "2022-12-01",
            "summary": "我国首部专门打击治理电信网络诈骗的法律",
            "key_points": [
                "明确各方主体责任",
                "建立反诈工作机制",
                "加强预警和劝阻",
                "严格法律责任"
            ]
        },
        {
            "id": "law_002",
            "title": "中华人民共和国刑法（节选）",
            "articles": ["第266条 诈骗罪", "第287条之一 非法利用信息网络罪"],
            "summary": "关于诈骗及相关犯罪的刑事处罚规定"
        },
        {
            "id": "law_003",
            "title": "关于办理电信网络诈骗等刑事案件适用法律若干问题的意见",
            "publish_date": "2016-12-19",
            "summary": "两高一部关于电信网络诈骗刑事案件办理的司法解释"
        }
    ]
    
    return KnowledgeBaseResponse(data={
        "total": len(laws),
        "laws": laws
    })


@router.get("/knowledge/stats")
async def get_knowledge_stats():
    """
    获取知识库统计
    """
    try:
        # 获取RAG服务统计
        rag_stats = rag_service.get_knowledge_base_stats()
        
        # 获取向量存储统计
        vector_stats = vector_store.get_collection_stats()
        
        return KnowledgeBaseResponse(data={
            "rag_knowledge_bases": rag_stats,
            "vector_collections": vector_stats,
            "total_documents": sum(
                s.get("document_count", 0) for s in rag_stats.values()
            )
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/knowledge/{doc_id}")
async def delete_knowledge(doc_id: str, kb_name: str = "prevention_knowledge"):
    """
    删除知识库文档
    """
    try:
        # 从RAG服务删除
        success = await rag_service.delete_document(kb_name, doc_id)
        
        if success:
            return {"code": 200, "message": "文档已删除"}
        else:
            raise HTTPException(status_code=404, detail="文档不存在")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
