import logging
from qdrant_client import QdrantClient
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

class QdrantConnector:
    """
    Manages connections to the Qdrant Vector Database.
    Defaults to settings configuration, with graceful fallback to in-memory mode
    to avoid local Docker dependencies during development/testing.
    """
    @staticmethod
    def get_client() -> QdrantClient:
        # Check if settings suggest in-memory fallback
        if settings.QDRANT_HOST == "memory" or settings.QDRANT_HOST == ":memory:":
            logger.info("Using in-memory Qdrant client.")
            return QdrantClient(":memory:")
            
        try:
            logger.info(f"Attempting connection to Qdrant at {settings.QDRANT_HOST}:{settings.QDRANT_PORT}...")
            # Set timeout to fail quickly if Qdrant server is not running
            client = QdrantClient(
                host=settings.QDRANT_HOST,
                port=settings.QDRANT_PORT,
                timeout=3.0
            )
            # Try to list collections as a quick health check
            client.get_collections()
            logger.info("Successfully connected to external Qdrant database server.")
            return client
        except Exception as e:
            logger.warning(
                f"Could not connect to external Qdrant at {settings.QDRANT_HOST}:{settings.QDRANT_PORT} due to: {e}. "
                "Gracefully falling back to local in-memory Qdrant instance."
            )
            return QdrantClient(":memory:")
