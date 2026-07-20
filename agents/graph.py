import logging
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END

# Import specialists
from agents.telemetry_agent import TelemetryAgent
from agents.repository_agent import RepositoryAgent
from agents.coordinator import CoordinatorAgent

logger = logging.getLogger(__name__)

# State definition
class EvolutionState(TypedDict):
    project_id: int
    insights: Dict[str, Any]
    target_files: List[str]
    new_suggestions: List[Dict[str, Any]]
    logs: List[str]

# Node functions
def run_telemetry(state: EvolutionState) -> Dict[str, Any]:
    logs = state.get("logs", [])
    logs.append("Executing Telemetry specialist node...")
    
    agent = TelemetryAgent()
    insights = agent.analyze()
    
    return {
        "insights": insights,
        "logs": logs
    }

async def run_repository(state: EvolutionState) -> Dict[str, Any]:
    logs = state.get("logs", [])
    logs.append("Executing Repository specialist node...")
    
    agent = RepositoryAgent()
    insights = state.get("insights", {})
    
    # Identify target files based on anomalies
    target_files = []
    
    # Caching / latency bottlenecks
    for lat in insights.get("latency_bottlenecks", []):
        screen = lat["screen"]
        snippets = await agent.locate_files_for_insight("performance latency", screen)
        for s in snippets:
            target_files.append(s["filename"])
            
    # Unused screen navigation
    for us in insights.get("unused_screens", []):
        screen = us["screen"]
        snippets = await agent.locate_files_for_insight("unused screen routing", "ClientAppContainer")
        for s in snippets:
            target_files.append(s["filename"])
            
    # CTA conversions
    if insights.get("cta_stats", {}).get("ctr", 100.0) < 5.0 and insights.get("cta_stats", {}).get("views", 0) > 0:
        snippets = await agent.locate_files_for_insight("cta conversion optimization", "SubscribeCard")
        for s in snippets:
            target_files.append(s["filename"])
            
    target_files = list(set(target_files))
    logs.append(f"Located target files: {target_files}")
    
    return {
        "target_files": target_files,
        "logs": logs
    }

async def run_coordinator(state: EvolutionState) -> Dict[str, Any]:
    logs = state.get("logs", [])
    logs.append("Executing Coordinator synthesiser node...")
    
    project_id = state.get("project_id", 1)
    agent = CoordinatorAgent()
    
    # Run the cycle to generate LLM completions and store AISuggestions
    new_suggs = await agent.run_evolution_cycle(project_id=project_id)
    logs.append(f"Coordinator created suggestions: {[s['title'] for s in new_suggs]}")
    
    return {
        "new_suggestions": new_suggs,
        "logs": logs
    }

# Build StateGraph
workflow = StateGraph(EvolutionState)

# Add Nodes
workflow.add_node("telemetry_agent", run_telemetry)
workflow.add_node("repository_agent", run_repository)
workflow.add_node("coordinator_agent", run_coordinator)

# Connect Edges
workflow.set_entry_point("telemetry_agent")
workflow.add_edge("telemetry_agent", "repository_agent")
workflow.add_edge("repository_agent", "coordinator_agent")
workflow.add_edge("coordinator_agent", END)

# Compile
compiled_graph = workflow.compile()

# Public runner helper
async def execute_agent_pipeline(project_id: int = 1) -> Dict[str, Any]:
    initial_state = {
        "project_id": project_id,
        "insights": {},
        "target_files": [],
        "new_suggestions": [],
        "logs": ["Starting LangGraph Multi-Agent Pipeline..."]
    }
    
    logger.info("LangGraph: Initiating agent execution stream...")
    final_state = await compiled_graph.ainvoke(initial_state)
    logger.info("LangGraph: Pipeline finished execution.")
    return {
        "suggestions": final_state["new_suggestions"],
        "logs": final_state["logs"],
        "insights_summary": final_state["insights"]
    }
