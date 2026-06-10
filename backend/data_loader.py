"""
数据加载脚本
将现有JSON数据加载到向量数据库
"""
import json
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from app.services.vector_store import VectorStoreService
from app.services.rag_service import rag_service
from app.services.langchain_llm import langchain_llm
from app.core.config import settings
from langchain_core.documents import Document


def load_json_data(file_path: str) -> list:
    """加载JSON数据文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('source_data', [])


def extract_fraud_cases():
    """提取诈骗案例数据"""
    cases = []
    
    # 数据源文件
    data_files = [
        ("../项目一/网络爬取的反诈案例/搜狗-诈骗套路.json", "诈骗套路"),
        ("../项目一/网络爬取的反诈案例/搜狗反诈.json", "反诈案例"),
        ("../项目一/网络爬取的反诈案例/搜狗诈骗预警.json", "诈骗预警"),
        ("../项目一/网络爬取的反诈案例/百度反诈.json", "百度案例"),
    ]
    
    for file_path, source_type in data_files:
        if not os.path.exists(file_path):
            print(f"文件不存在: {file_path}")
            continue
        
        print(f"正在加载: {file_path}")
        
        try:
            data = load_json_data(file_path)
            
            for item in data:
                title = item.get('title', '')
                content = item.get('content', '')
                
                if not content:
                    continue
                
                # 提取关键信息
                case = {
                    'title': title,
                    'content': content[:2000],  # 限制长度
                    'source': source_type,
                    'type': classify_case_type(title + content)
                }
                cases.append(case)
                
        except Exception as e:
            print(f"加载文件失败 {file_path}: {e}")
    
    return cases


def classify_case_type(text: str) -> str:
    """分类案例类型"""
    type_keywords = {
        '刷单返利': ['刷单', '返利', '佣金', '垫付'],
        '虚假贷款': ['贷款', '借贷', '下款', '保证金', '解冻'],
        '冒充公检法': ['公安', '检察院', '法院', '警察', '逮捕令', '通缉令'],
        '冒充客服': ['客服', '退款', '理赔', '订单'],
        '杀猪盘': ['投资', '博彩', '杀猪盘', '网恋', '交友'],
        '虚假征信': ['征信', '信用', '黑名单', '逾期'],
        '冒充领导': ['领导', '老板', '转账', '急用'],
        '网络购物': ['购物', '低价', '秒杀', '代购'],
        '游戏交易': ['游戏', '装备', '账号', '充值'],
        '机票退改': ['机票', '航班', '退改', '延误'],
    }
    
    for case_type, keywords in type_keywords.items():
        if any(kw in text for kw in keywords):
            return case_type
    
    return '其他'


def load_to_vector_store(cases: list):
    """加载案例到向量数据库"""
    print(f"\n正在加载 {len(cases)} 个案例到向量数据库...")
    
    # 初始化服务
    vector_store = VectorStoreService()
    vector_store.initialize()
    
    # 添加案例
    for i, case in enumerate(cases):
        try:
            vector_store.add_fraud_case(
                case_type=case['type'],
                title=case['title'],
                content=case['content'],
                metadata={
                    'source': case['source'],
                    'index': i
                }
            )
            
            if (i + 1) % 10 == 0:
                print(f"已加载 {i + 1}/{len(cases)} 个案例")
                
        except Exception as e:
            print(f"添加案例失败: {e}")
    
    # 持久化
    vector_store.persist()
    print(f"成功加载 {len(cases)} 个案例到向量数据库")


def load_to_rag_knowledge_base(cases: list):
    """加载案例到RAG知识库"""
    print(f"\n正在加载 {len(cases)} 个案例到RAG知识库...")
    
    # 初始化服务
    langchain_llm.initialize()
    rag_service.initialize()
    
    # 创建文档
    documents = []
    for case in cases:
        doc = Document(
            page_content=case['content'],
            metadata={
                'title': case['title'],
                'type': case['type'],
                'source': case['source']
            }
        )
        documents.append(doc)
    
    # 分批添加
    batch_size = 50
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i+batch_size]
        try:
            rag_service.add_documents('fraud_cases', batch)
            print(f"已加载 {min(i+batch_size, len(documents))}/{len(documents)} 个文档")
        except Exception as e:
            print(f"批量添加失败: {e}")
    
    print(f"成功加载到RAG知识库")


def generate_prevention_knowledge():
    """生成防范知识"""
    tips = [
        {
            'category': '通用防范',
            'title': '三不一多原则',
            'content': '未知链接不点击、陌生来电不轻信、个人信息不透露、转账汇款多核实',
            'tags': ['通用', '原则']
        },
        {
            'category': '通用防范',
            'title': '六个一律',
            'content': '谈到银行卡一律挂掉；谈到中奖一律挂掉；谈到公检法一律挂掉；短信让点链接一律删掉；微信不认识的人发链接一律不点；提到安全账户一律是诈骗',
            'tags': ['通用', '口诀']
        },
        {
            'category': '刷单防范',
            'title': '识别刷单诈骗',
            'content': '所有刷单都是诈骗！不要有"贪图小便宜"的心理，不要轻信所谓的高额回报，不要轻易点击陌生链接。',
            'tags': ['刷单', '返利']
        },
        {
            'category': '贷款防范',
            'title': '识别虚假贷款',
            'content': '任何声称"无抵押、无担保、低利率、放款快"的贷款，要求先交手续费、保证金、解冻费的都是诈骗！',
            'tags': ['贷款', '借贷']
        },
        {
            'category': '冒充公检法防范',
            'title': '识别冒充公检法',
            'content': '公检法机关绝不会通过电话办案，不会设立"安全账户"，不会要求转账汇款。遇到此类电话立即挂断！',
            'tags': ['公检法', '冒充']
        },
        {
            'category': '客服防范',
            'title': '识别冒充客服',
            'content': '电商客服不会主动要求退款，退款会原路返回。不要点击陌生链接，不要在陌生网站填写银行卡信息。',
            'tags': ['客服', '退款']
        },
    ]
    
    vector_store = VectorStoreService()
    vector_store.initialize()
    
    for tip in tips:
        vector_store.add_prevention_knowledge(
            category=tip['category'],
            title=tip['title'],
            content=tip['content'],
            tags=tip['tags']
        )
    
    vector_store.persist()
    print(f"已加载 {len(tips)} 条防范知识")


def main():
    """主函数"""
    print("=" * 60)
    print("反诈数据加载工具")
    print("=" * 60)
    
    # 提取案例数据
    print("\n[1/4] 正在提取案例数据...")
    cases = extract_fraud_cases()
    print(f"提取了 {len(cases)} 个案例")
    
    # 加载到向量数据库
    print("\n[2/4] 正在加载到向量数据库...")
    load_to_vector_store(cases)
    
    # 加载到RAG知识库
    print("\n[3/4] 正在加载到RAG知识库...")
    load_to_rag_knowledge_base(cases)
    
    # 生成防范知识
    print("\n[4/4] 正在加载防范知识...")
    generate_prevention_knowledge()
    
    print("\n" + "=" * 60)
    print("数据加载完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
