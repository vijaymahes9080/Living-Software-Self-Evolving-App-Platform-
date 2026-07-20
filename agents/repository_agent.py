import logging
from typing import List, Dict, Any
from backend.app.services.embeddings import embedding_service
from backend.app.services.vector_store import vector_store

logger = logging.getLogger(__name__)

class RepositoryAgent:
    """
    Repository Specialist Agent.
    Searches the indexed codebase semantically or structure-wise to locate relevant files for refactoring.
    """
    def __init__(self):
        pass

    async def locate_files_for_insight(self, insight_type: str, screen_name: str) -> List[Dict[str, Any]]:
        logger.info(f"Repository Agent: Locating files for screen '{screen_name}' and issue type '{insight_type}'...")
        
        # Build query for semantic search
        query = f"component or screen representing {screen_name} with {insight_type}"
        
        # Generate query embedding
        query_vector = await embedding_service.get_embedding(query)
        
        # Find in Qdrant Vector Store
        results = vector_store.search_snippets(query_vector, limit=5)
        
        # Filter results that relate to the screen_name
        matched_results = []
        for r in results:
            filename_lower = r["filename"].lower()
            screen_lower = screen_name.lower()
            if screen_lower in filename_lower or any(screen_lower in imp.lower() for imp in r.get("imports", [])):
                matched_results.append(r)
                
        # If no strict match, return all results
        if not matched_results:
            matched_results = results
            
        logger.info(f"Repository Agent: Semantic search found {len(matched_results)} matching snippets.")
        return matched_results
