"""
Vector Store Service - With Fallback
"""
import os
import uuid
from typing import List, Dict, Any, Optional
from loguru import logger

# Try to import ChromaDB
try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logger.warning("ChromaDB not available - using fallback mode")

# Try to import sentence-transformers
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("Sentence-transformers not available - using fallback mode")

from app.core.config import settings


class VectorStoreService:
    """Vector Store with fallback"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self.client = None
        self.embedding_model = None
        self.collections = {}
        self._initialized = True
        self.fallback_data = []  # Store in memory when DB unavailable
    
    def initialize(self):
        """Initialize vector store"""
        if not CHROMADB_AVAILABLE or not SENTENCE_TRANSFORMERS_AVAILABLE:
            logger.warning("Vector store in fallback mode (in-memory only)")
            return
        
        try:
            os.makedirs(settings.VECTOR_DB_PATH, exist_ok=True)
            
            # New ChromaDB API (0.4.x+) - Use PersistentClient for local storage
            self.client = chromadb.PersistentClient(
                path=settings.VECTOR_DB_PATH,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Try to load embedding model from local path first, then fallback to HuggingFace
            try:
                logger.info(f"Loading embedding model...")
                os.environ['TOKENIZERS_PARALLELISM'] = 'false'

                # Check for local model first (go up from services/ -> app/ -> backend/ -> anti_fraud_system/ -> AAA项目/)
                local_model_path = os.path.abspath(os.path.join(
                    os.path.dirname(__file__),  # .../backend/app/services/
                    "..", "..", "..", "..",    # up to AAA项目/
                    "models", "paraphrase-MiniLM-L3-v2"
                ))
                logger.info(f"Checking local model at: {local_model_path}")

                if os.path.isdir(local_model_path) and os.path.exists(
                    os.path.join(local_model_path, "modules.json")
                ):
                    logger.info(f"Loading model from local path: {local_model_path}")
                    self.embedding_model = SentenceTransformer(local_model_path)
                else:
                    logger.warning(f"Local model not found at {local_model_path}, downloading...")
                    if not os.environ.get('HF_ENDPOINT'):
                        os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
                    # Disable SSL verify for download behind corporate proxy
                    import ssl
                    ssl._create_default_https_context = ssl._create_unverified_context
                    self.embedding_model = SentenceTransformer('paraphrase-MiniLM-L3-v2')

                logger.info("Embedding model loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load embedding model: {e}")
                logger.warning("Vector store will use keyword matching fallback")
                self.embedding_model = None
            
            # Init collections
            for name in ["fraud_cases", "prevention_tips"]:
                try:
                    collection = self.client.get_or_create_collection(
                        name=name, metadata={"hnsw:space": "cosine"}
                    )
                    self.collections[name] = collection
                except Exception as e:
                    logger.error(f"Collection {name} init failed: {e}")
            
            logger.info("Vector store initialized")
            
        except Exception as e:
            logger.error(f"Vector store init failed: {e}")
    
    def embed_text(self, text: str) -> List[float]:
        """Embed text"""
        if not text or not text.strip():
            return []
        
        if self.embedding_model and SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                embedding = self.embedding_model.encode(text, normalize_embeddings=True)
                return embedding.tolist()
            except Exception as e:
                logger.error(f"Embedding failed: {e}")
        
        # Return empty vector as fallback
        return [0.0] * 768
    
    def add_fraud_case(self, case_type: str, title: str, content: str, metadata: Optional[Dict] = None) -> str:
        """Add fraud case"""
        case_id = str(uuid.uuid4())
        
        if CHROMADB_AVAILABLE and "fraud_cases" in self.collections:
            try:
                embedding = self.embed_text(content)
                meta = {"case_type": case_type, "title": title}
                if metadata:
                    meta.update(metadata)
                
                self.collections["fraud_cases"].add(
                    ids=[case_id], embeddings=[embedding], documents=[content], metadatas=[meta]
                )
            except Exception as e:
                logger.error(f"Add case failed: {e}")
        
        # Also store in fallback
        self.fallback_data.append({
            "id": case_id, "type": case_type, "title": title, "content": content
        })
        
        return case_id
    
    def search_similar_cases(self, query: str, top_k: int = 5, case_type: Optional[str] = None) -> List[Dict]:
        """Search similar cases"""
        if CHROMADB_AVAILABLE and "fraud_cases" in self.collections and self.embedding_model:
            try:
                query_embedding = self.embed_text(query)
                where_filter = {"case_type": case_type} if case_type else None
                
                results = self.collections["fraud_cases"].query(
                    query_embeddings=[query_embedding], n_results=top_k, where=where_filter
                )
                
                cases = []
                for i in range(len(results["ids"][0])):
                    cases.append({
                        "id": results["ids"][0][i],
                        "content": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "similarity": 1 - results["distances"][0][i] if results["distances"] else 0
                    })
                return cases
            except Exception as e:
                logger.error(f"Search failed: {e}")
        
        # Fallback: simple keyword matching
        query_lower = query.lower()
        matches = []
        for item in self.fallback_data:
            score = 0
            if query_lower in item["content"].lower():
                score += 0.5
            if query_lower in item["title"].lower():
                score += 0.3
            if score > 0:
                matches.append({**item, "similarity": score})
        
        matches.sort(key=lambda x: x["similarity"], reverse=True)
        return matches[:top_k]
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get stats"""
        stats = {"mode": "fallback" if not CHROMADB_AVAILABLE else "chromadb"}
        
        if CHROMADB_AVAILABLE:
            for name, collection in self.collections.items():
                try:
                    stats[name] = {"count": collection.count()}
                except:
                    stats[name] = {"count": 0}
        
        stats["fallback_count"] = len(self.fallback_data)
        return stats


vector_store = VectorStoreService()
