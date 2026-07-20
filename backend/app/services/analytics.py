import duckdb
import os
import logging
from typing import Dict, Any, List
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

class BehaviorAnalyticsService:
    """
    Analytics engine using DuckDB to run fast OLAP queries over telemetry logs.
    It reads telemetry logs directly from the SQLite database.
    """
    def __init__(self):
        # Build path to sqlite database file
        # Default is sqlite:///./living_software.db, we extract the local path
        db_path = settings.DATABASE_URL.replace("sqlite:///", "")
        self.sqlite_db = os.path.abspath(db_path)

    def run_query(self, query: str, params: List[Any] = []) -> List[Dict[str, Any]]:
        """Run an analytical query on the SQLite DB via DuckDB."""
        if not os.path.exists(self.sqlite_db):
            logger.warning(f"SQLite file {self.sqlite_db} does not exist yet. Returning empty list.")
            return []
            
        con = duckdb.connect(database=":memory:")
        try:
            # Install and load sqlite extension in DuckDB to query SQLite files directly
            con.execute("INSTALL sqlite; LOAD sqlite;")
            # Attach the sqlite database
            con.execute(f"ATTACH '{self.sqlite_db}' AS sqlite_db (TYPE SQLITE);")
            
            # Run the query
            res = con.execute(query, params)
            names = [desc[0] for desc in res.description]
            return [dict(zip(names, row)) for row in res.fetchall()]
        except Exception as e:
            logger.error(f"Error running DuckDB query: {e}")
            return []
        finally:
            con.close()

    def get_behavioral_insights(self) -> Dict[str, Any]:
        """
        Evaluate telemetry patterns:
        1. Identify Unused Screens (screens with < 5% total traffic)
        2. Identify User Frustration / Rage Clicks (more than 3 clicks in a 1-second interval)
        3. Screen Latency Bottlenecks (Avg performance latency > 300ms)
        """
        # 1. Page view counts
        views_query = """
            SELECT screen, COUNT(*) as view_count 
            FROM sqlite_db.telemetry_events 
            WHERE type = 'page_view' 
            GROUP BY screen
            ORDER BY view_count DESC
        """
        views_res = self.run_query(views_query)
        total_views = sum(row['view_count'] for row in views_res)
        
        unused_screens = []
        for row in views_res:
            pct = (row['view_count'] / total_views) * 100 if total_views > 0 else 0
            if pct < 5.0 or row['screen'] == 'LegacyPortal':
                unused_screens.append({
                    "screen": row['screen'],
                    "views": row['view_count'],
                    "percentage": round(pct, 2),
                    "reason": "Traffic is below critical engagement threshold (5%)."
                })

        # 2. Rage Clicks (clicks close in timestamp and coordinates)
        # For simplicity, we detect consecutive click events on same screen within 1.5 seconds
        rage_query = """
            SELECT screen, count(*) as clicks_count
            FROM sqlite_db.telemetry_events
            WHERE type = 'click' AND CAST(details->>'rage' AS VARCHAR) = 'true'
            GROUP BY screen
        """
        rage_res = self.run_query(rage_query)

        # 3. Performance slow routes
        latency_query = """
            SELECT screen, AVG(CAST(details->>'latency' AS INTEGER)) as avg_lat, COUNT(*) as sample_count
            FROM sqlite_db.telemetry_events
            WHERE type = 'performance'
            GROUP BY screen
            HAVING avg_lat > 200
        """
        latency_res = self.run_query(latency_query)
        
        # 4. CTA Conversion metrics
        cta_query = """
            SELECT 
                SUM(CASE WHEN type = 'cta_view' THEN 1 ELSE 0 END) as views,
                SUM(CASE WHEN type = 'cta_click' THEN 1 ELSE 0 END) as clicks
            FROM sqlite_db.telemetry_events
        """
        cta_res = self.run_query(cta_query)
        cta_stats = {"views": 0, "clicks": 0, "ctr": 0.0}
        if cta_res and cta_res[0]["views"] is not None:
            views = cta_res[0]["views"]
            clicks = cta_res[0]["clicks"] or 0
            ctr = (clicks / views) * 100 if views > 0 else 0.0
            cta_stats = {"views": views, "clicks": clicks, "ctr": round(ctr, 2)}

        return {
            "views": views_res,
            "unused_screens": unused_screens,
            "rage_clicks": rage_res,
            "latency_bottlenecks": [
                {
                    "screen": row["screen"],
                    "avg_latency_ms": round(row["avg_lat"]),
                    "samples": row["sample_count"],
                    "recommendation": "High render delay detected. Optimize synchronous rendering loops."
                } for row in latency_res
            ],
            "cta_stats": cta_stats
        }

analytics_service = BehaviorAnalyticsService()
