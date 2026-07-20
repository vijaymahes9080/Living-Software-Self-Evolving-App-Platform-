from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any

from agents.graph import execute_agent_pipeline

router = APIRouter()

class AgentRunRequest(BaseModel):
    project_id: int = 1

class AgentRunResponse(BaseModel):
    status: str
    suggestions: List[Dict[str, Any]]
    logs: List[str]
    insights: Dict[str, Any]

@router.post("/run", response_model=AgentRunResponse)
async def run_agents(request: AgentRunRequest):
    """
    Triggers the LangGraph multi-agent pipeline:
    Analyzes telemetry, searches code, and proposes suggestions.
    """
    try:
        result = await execute_agent_pipeline(project_id=request.project_id)
        return {
            "status": "success",
            "suggestions": result["suggestions"],
            "logs": result["logs"],
            "insights": result["insights_summary"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent runtime failure: {str(e)}"
        )
