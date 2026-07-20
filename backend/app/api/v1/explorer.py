from fastapi import APIRouter, Depends, Query, HTTPException
from typing import List, Dict, Any

from repository_engine.parser import RepositoryParser
from backend.app.services.embeddings import embedding_service
from backend.app.services.vector_store import vector_store

router = APIRouter()

# Global target repository root path config
REPO_PATH = "src/client-app"

@router.post("/index")
async def index_repository():
    """Scan and parse local client code repo, embedding functions/classes into memory Qdrant."""
    if not os.path.exists(REPO_PATH):
        # Create a mock base repository directory structure if missing
        os.makedirs(REPO_PATH, exist_ok=True)
        
    parser = RepositoryParser(root_path=REPO_PATH)
    files = parser.scan_files()
    
    all_snippets = []
    for file_path in files:
        snippets = parser.parse_file(file_path)
        all_snippets.extend(snippets)
        
    if not all_snippets:
        return {"message": "No code files discovered in target folder", "indexed_count": 0}
        
    # Generate embeddings asynchronously
    embeddings = []
    for snippet in all_snippets:
        emb = await embedding_service.get_embedding(snippet["code"])
        embeddings.append(emb)
        
    # Index in local Qdrant memory
    vector_store.index_snippets(all_snippets, embeddings)
    
    return {
        "message": "Repository indexed successfully",
        "files_scanned": len(files),
        "snippets_indexed": len(all_snippets)
    }

import os

@router.get("/search")
async def search_repository(query: str = Query(..., min_length=2)):
    """Perform semantic search across classes, components, and functions in the repository."""
    # Generate query embedding vector
    query_vector = await embedding_service.get_embedding(query)
    
    # Search in local Qdrant Vector DB
    results = vector_store.search_snippets(query_vector, limit=5)
    return results

@router.get("/files")
def list_repository_files():
    """List structural details of the codebase path."""
    parser = RepositoryParser(root_path=REPO_PATH)
    try:
        files = parser.scan_files()
        details = []
        for file in files:
            rel = os.path.relpath(file, REPO_PATH)
            size = os.path.getsize(file)
            details.append({
                "filename": rel,
                "size_bytes": size,
                "extension": os.path.splitext(file)[1]
            })
        return details
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
