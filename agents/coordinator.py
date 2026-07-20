import json
import logging
from typing import List, Dict, Any
from backend.app.core.database import SessionLocal
from backend.app.models.schemas import AISuggestion, Project
from backend.app.services.llm import llm_client
from agents.telemetry_agent import TelemetryAgent
from agents.repository_agent import RepositoryAgent

logger = logging.getLogger(__name__)

class CoordinatorAgent:
    """
    Coordinator Agent.
    Orchestrates Telemetry Specialist and Repository Specialist, calls the LLM Client
    to generate refactoring solutions, and logs suggestions in the database.
    """
    def __init__(self):
        self.telemetry_agent = TelemetryAgent()
        self.repository_agent = RepositoryAgent()

    async def run_evolution_cycle(self, project_id: int = 1) -> List[Dict[str, Any]]:
        logger.info(f"Coordinator: Starting evolution cycle for project ID {project_id}...")
        
        # 1. Fetch telemetry insights
        insights = self.telemetry_agent.analyze()
        
        db = SessionLocal()
        new_suggestions = []
        
        try:
            # Verify project exists
            project = db.query(Project).filter(Project.id == project_id).first()
            if not project:
                logger.error(f"Coordinator: Project {project_id} not found in database.")
                return []
                
            # 2. Process Performance Latency Anomaly
            latency_bottlenecks = insights.get("latency_bottlenecks", [])
            for lat in latency_bottlenecks:
                screen = lat["screen"]
                logger.info(f"Coordinator: Found performance bottleneck in screen '{screen}'.")
                
                # Locate relevant files
                snippets = await self.repository_agent.locate_files_for_insight("performance latency", screen)
                if not snippets:
                    continue
                
                # Build prompt for LLM
                snippet_code = snippets[0]["code"]
                filename = snippets[0]["filename"]
                
                system_prompt = (
                    "You are an AI core refactoring agent. Suggest performance caching optimizations. "
                    "You MUST respond ONLY with a JSON object in the following format:\n"
                    "{\n"
                    "  \"explanation\": {\n"
                    "    \"why\": \"Description of the issue\",\n"
                    "    \"risk\": \"low|medium|high\",\n"
                    "    \"confidence\": 95.0,\n"
                    "    \"expected_impact\": \"Description of impact\",\n"
                    "    \"performance_impact\": \"Description of performance changes\"\n"
                    "  },\n"
                    "  \"patches\": [\n"
                    "    {\n"
                    "      \"filename\": \"relative/file/path.tsx\",\n"
                    "      \"before\": \"exact original block of code to replace\",\n"
                    "      \"after\": \"exact replacement block of code\"\n"
                    "    }\n"
                    "  ]\n"
                    "}"
                )
                
                user_prompt = (
                    f"Optimize the slow performance latency of screen '{screen}' in file '{filename}'.\n"
                    f"Code snippet:\n{snippet_code}\n"
                    "Make sure the patch before block matches the original code exactly, including spacing."
                )
                
                # Call LLM
                llm_response = await llm_client.get_completion(system_prompt, user_prompt)
                
                # Parse and Save Suggestion
                suggestion_data = self._parse_llm_response(llm_response, filename)
                if suggestion_data:
                    sugg = self._save_suggestion(db, project_id, "Optimize Performance Latency - " + screen, 
                                          f"Add local cache or optimize query load to reduce render time on screen {screen}.",
                                          "performance", suggestion_data)
                    new_suggestions.append(sugg)

            # 3. Process Unused Screen Anomaly
            unused_screens = insights.get("unused_screens", [])
            for us in unused_screens:
                screen = us["screen"]
                logger.info(f"Coordinator: Found unused screen '{screen}' proposed for pruning.")
                
                # We need to find container code referencing this tab
                snippets = await self.repository_agent.locate_files_for_insight("unused screen routing", "ClientAppContainer")
                if not snippets:
                    continue
                    
                snippet_code = snippets[0]["code"]
                filename = snippets[0]["filename"]
                
                system_prompt = (
                    "You are an AI code cleanup agent. Remove deprecated screen tabs from layouts. "
                    "You MUST respond ONLY with a JSON object in the standard explanation/patches structure."
                )
                user_prompt = (
                    f"Prune the unused screen navigation button for '{screen}' in the container file '{filename}'.\n"
                    f"Code snippet:\n{snippet_code}"
                )
                
                llm_response = await llm_client.get_completion(system_prompt, user_prompt)
                suggestion_data = self._parse_llm_response(llm_response, filename)
                if suggestion_data:
                    sugg = self._save_suggestion(db, project_id, f"Prune Deprecated Navigation - {screen}", 
                                          f"Telemetry records low traffic for {screen}. Pruning tab simplifies navigation layouts.",
                                          "cleanup", suggestion_data)
                    new_suggestions.append(sugg)

            # 4. Process CTA Conversion Anomaly (Rage clicks or low CTR)
            cta_stats = insights.get("cta_stats", {})
            rage_clicks = insights.get("rage_clicks", [])
            
            # If CTR is low (e.g. < 5%) or rage clicks exist, propose a UI conversion optimization
            if (cta_stats.get("ctr", 100.0) < 5.0 and cta_stats.get("views", 0) > 0) or len(rage_clicks) > 0:
                logger.info("Coordinator: Telemetry detects conversion bottlenecks on CTA banners.")
                
                snippets = await self.repository_agent.locate_files_for_insight("cta conversion optimization", "SubscribeCard")
                if snippets:
                    snippet_code = snippets[0]["code"]
                    filename = snippets[0]["filename"]
                    
                    system_prompt = (
                        "You are an AI UI specialist agent. Revamp CTA card layout using modern premium glassmorphism, scale hover effects, and glows to boost conversion rates. "
                        "You MUST respond ONLY with a JSON object in the standard explanation/patches structure."
                    )
                    user_prompt = (
                        f"Optimize CTA Subscribe Now banner in file '{filename}' to fix low engagement metrics.\n"
                        f"Code snippet:\n{snippet_code}"
                    )
                    
                    llm_response = await llm_client.get_completion(system_prompt, user_prompt)
                    suggestion_data = self._parse_llm_response(llm_response, filename)
                    if suggestion_data:
                        sugg = self._save_suggestion(db, project_id, "Enhance CTA Conversion - SubscribeCard",
                                              "Redesign CTA with rich gradients and interactive transitions to drive user subscriptions.",
                                              "ui", suggestion_data)
                        new_suggestions.append(sugg)
                        
            db.commit()
            logger.info(f"Coordinator: Evolution cycle completed, created {len(new_suggestions)} suggestions.")
            return new_suggestions
            
        except Exception as e:
            logger.error(f"Coordinator: Error in evolution cycle: {e}", exc_info=True)
            db.rollback()
            return []
        finally:
            db.close()

    def _parse_llm_response(self, text: str, default_filename: str) -> Dict[str, Any]:
        try:
            # Clean possible markdown wrap ```json ... ```
            cleaned = text.strip()
            if cleaned.startswith("```"):
                lines = cleaned.split("\n")
                if lines[0].startswith("```json"):
                    cleaned = "\n".join(lines[1:-1])
                elif lines[0].startswith("```"):
                    cleaned = "\n".join(lines[1:-1])
            
            data = json.loads(cleaned)
            # Ensure patches is list and has correct files
            if "patches" in data and isinstance(data["patches"], list):
                for p in data["patches"]:
                    if not p.get("filename"):
                        p["filename"] = default_filename
                return data
            return {}
        except Exception as e:
            logger.error(f"Coordinator: Failed to parse LLM suggestion JSON: {e}. Raw response: {text}")
            return {}

    def _save_suggestion(self, db, project_id: int, title: str, description: str, 
                         category: str, suggestion_data: Dict[str, Any]) -> Dict[str, Any]:
        explanation = suggestion_data.get("explanation", {})
        patches = suggestion_data.get("patches", [])
        
        # Check if identical suggestion already exists in pending
        existing = db.query(AISuggestion).filter(
            AISuggestion.project_id == project_id,
            AISuggestion.title == title,
            AISuggestion.status == "pending"
        ).first()
        
        if existing:
            logger.info(f"Coordinator: Suggestion '{title}' already exists as pending. Skipping database insertion.")
            return {
                "id": existing.id,
                "title": existing.title,
                "status": existing.status
            }
            
        # Create suggestion object
        new_sugg = AISuggestion(
            project_id=project_id,
            title=title,
            description=description,
            category=category,
            risk=explanation.get("risk", "low"),
            confidence=float(explanation.get("confidence", 80.0)),
            explanation=explanation,
            diff_content=patches,
            status="pending"
        )
        db.add(new_sugg)
        db.flush() # Populate ID
        
        return {
            "id": new_sugg.id,
            "title": new_sugg.title,
            "status": new_sugg.status
        }
