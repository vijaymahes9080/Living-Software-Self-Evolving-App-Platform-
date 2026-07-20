import httpx
import hashlib
import numpy as np
import logging
from typing import List
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    """
    Generates text embeddings using Hugging Face Inference API or a local fallback.
    Default model: nomic-ai/nomic-embed-text
    """
    def __init__(self):
        self.api_key = settings.LLM_API_KEY
        self.model = "nomic-ai/nomic-embed-text"
        self.dimension = 768 # Standard Nomic dimension size
        
    async def get_embedding(self, text: str) -> List[float]:
        if not self.api_key:
            return self._fallback_embedding(text)
            
        url = f"https://api-inference.huggingface.co/pipeline/feature-extraction/{self.model}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {"inputs": text, "options": {"wait_for_model": True}}
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                if response.status_code == 200:
                    result = response.json()
                    # HF feature extraction returns a list or list of lists
                    if isinstance(result, list):
                        if len(result) > 0 and isinstance(result[0], list):
                            return result[0] # Take first token or flattened pool
                        return result
                    raise Exception(f"Unexpected response type: {type(result)}")
                else:
                    logger.warning(f"HF Embedding error {response.status_code}. Using fallback.")
                    return self._fallback_embedding(text)
        except Exception as e:
            logger.error(f"Failed to generate HF embedding: {e}. Reverting to hash fallback.")
            return self._fallback_embedding(text)

    def _fallback_embedding(self, text: str) -> List[float]:
        """
        Generates a deterministic 768-dimensional float vector based on the SHA-256 hash of the text.
        This allows offline vector comparisons to return stable results.
        """
        # Calculate SHA-256 of the text
        h = hashlib.sha256(text.encode('utf-8')).hexdigest()
        # Seed a pseudo-random generator with the hash
        seed = int(h[:8], 16)
        rng = np.random.default_rng(seed)
        
        # Generate a random normalized vector of size 768
        vec = rng.standard_normal(self.dimension)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()

embedding_service = EmbeddingService()
