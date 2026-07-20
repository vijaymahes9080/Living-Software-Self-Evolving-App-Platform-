from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Dict, Any
import logging
from vector_db.connector import QdrantConnector

logger = logging.getLogger(__name__)

class CodeVectorStore:
    """
    Local Vector Store wrapper connecting to Qdrant.
    Enables semantic lookup of codebase snippets.
    """
    def __init__(self):
        self.collection_name = "repository_code"
        self.vector_dim = 768 # Matches nomic-embed-text size
        
        # Initialize Qdrant Client
        logger.info("Initializing Qdrant client connection...")
        self.client = QdrantConnector.get_client()
        self._setup_collection()

    def _setup_collection(self):
        """Creates the collection configuration in memory."""
        self.client.recreate_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=self.vector_dim, distance=Distance.COSINE),
        )
        logger.info(f"Qdrant memory collection '{self.collection_name}' initialized.")

    def index_snippets(self, snippets: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Bulk upload parsed code snippets and their matching vectors to Qdrant."""
        points = []
        for idx, (snippet, vector) in enumerate(zip(snippets, embeddings)):
            points.append(
                PointStruct(
                    id=idx,
                    vector=vector,
                    payload={
                        "filename": snippet["file"],
                        "name": snippet["name"],
                        "type": snippet["type"],
                        "code": snippet["code"],
                        "start_line": snippet["start_line"],
                        "imports": snippet.get("imports", []),
                        "decorators": snippet.get("decorators", [])
                    }
                )
            )
            
        self.client.upsert(
            collection_name=self.collection_name,
            wait=True,
            points=points
        )
        logger.info(f"Indexed {len(points)} code snippets in memory vector store.")

    def search_snippets(self, query_vector: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """Query Qdrant memory collection for similar code structures."""
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit
        ).points
        
        hits = []
        for hit in results:
            hits.append({
                "score": hit.score,
                "filename": hit.payload["filename"],
                "name": hit.payload["name"],
                "type": hit.payload["type"],
                "code": hit.payload["code"],
                "start_line": hit.payload["start_line"],
                "imports": hit.payload.get("imports", []),
                "decorators": hit.payload.get("decorators", [])
            })
        return hits

vector_store = CodeVectorStore()
