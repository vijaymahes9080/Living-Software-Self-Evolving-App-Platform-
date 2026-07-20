from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import os

from backend.app.core.database import get_db
from backend.app.models.schemas import AISuggestion, DeploymentRecord
from evolution_engine.mutator import CodeMutator
from evolution_engine.sandbox import SandboxRunner
from rollback.registry import RollbackRegistry

router = APIRouter()

@router.get("/")
def list_suggestions(db: Session = Depends(get_db)):
    """List all AI-generated suggestions from the database."""
    suggestions = db.query(AISuggestion).order_by(AISuggestion.created_at.desc()).all()
    # Serialize DB objects into dicts
    serialized = []
    for s in suggestions:
        serialized.append({
            "id": s.id,
            "project_id": s.project_id,
            "title": s.title,
            "description": s.description,
            "category": s.category,
            "risk": s.risk,
            "confidence": s.confidence,
            "explanation": s.explanation,
            "diff_content": s.diff_content,
            "status": s.status,
            "created_at": s.created_at.isoformat()
        })
    return serialized

@router.post("/{suggestion_id}/apply")
async def apply_suggestion(suggestion_id: int, db: Session = Depends(get_db)):
    """
    Applies the code suggestion:
    1. Backs up target files.
    2. Applies modifications to disk.
    3. Runs syntax validation (Oxlint / Compiler).
    4. If passes: commits deployment.
    5. If fails: rolls back automatically and updates status.
    """
    sugg = db.query(AISuggestion).filter(AISuggestion.id == suggestion_id).first()
    if not sugg:
        raise HTTPException(status_code=404, detail="Suggestion not found")
        
    if sugg.status == "deployed":
        return {"status": "already_deployed", "message": "This suggestion is already deployed."}

    patches = sugg.diff_content # List[Dict[str, str]]
    if not patches:
        raise HTTPException(status_code=400, detail="Suggestion has no code patches.")

    filenames = list(set([p["filename"] for p in patches if "filename" in p]))
    
    # Initialize registries & engines with workspace root folder path
    workspace_root = "./"
    registry = RollbackRegistry(workspace_root=workspace_root)
    mutator = CodeMutator(workspace_root=workspace_root)
    sandbox = SandboxRunner(workspace_root=workspace_root)

    # 1. Create filesystem backup snapshot
    snapshot_path = registry.backup_files(suggestion_id, filenames)
    
    # 2. Mutate files on disk
    mutation_success = mutator.apply_patches(patches)
    if not mutation_success:
        sugg.status = "sandbox_failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Failed to apply file patches (exact match search block failed)."
        )

    # 3. Sandbox verification checks
    sandbox_logs = []
    sandbox_passed = True
    
    for fn in filenames:
        check_res = sandbox.run_checks(fn)
        sandbox_logs.append(f"Verification for {fn}:\n{check_res['logs']}")
        if not check_res["success"]:
            sandbox_passed = False

    # 4. Handle results
    if sandbox_passed:
        # Success path
        sugg.status = "sandbox_passed"
        
        # Save deployment record
        deployment = DeploymentRecord(
            project_id=sugg.project_id,
            suggestion_id=sugg.id,
            version_tag=f"v1.0.{sugg.id}",
            snapshot_path=snapshot_path,
            status="success",
            logs="\n".join(sandbox_logs)
        )
        db.add(deployment)
        
        # Change state to deployed
        sugg.status = "deployed"
        db.commit()
        
        return {
            "status": "deployed",
            "message": "Suggestion applied and successfully verified in sandbox!",
            "logs": "\n".join(sandbox_logs)
        }
    else:
        # Failure path - roll back
        logger_msg = "Sandbox checks failed. Triggering automatic rollback."
        sandbox_logs.append(logger_msg)
        
        # Restore files from backups
        restore_ok = registry.restore_backup(suggestion_id, filenames)
        if not restore_ok:
            sandbox_logs.append("CRITICAL: Automatic rollback failed to restore some files!")
            
        sugg.status = "sandbox_failed"
        
        deployment = DeploymentRecord(
            project_id=sugg.project_id,
            suggestion_id=sugg.id,
            version_tag=f"v1.0.{sugg.id}-failed",
            snapshot_path=snapshot_path,
            status="failed",
            logs="\n".join(sandbox_logs)
        )
        db.add(deployment)
        db.commit()
        
        return {
            "status": "sandbox_failed",
            "message": "Sandbox compile/syntax checks failed. Code has been rolled back automatically.",
            "logs": "\n".join(sandbox_logs)
        }

@router.post("/{suggestion_id}/rollback")
async def rollback_suggestion(suggestion_id: int, db: Session = Depends(get_db)):
    """
    Rolls back a previously deployed suggestion manually:
    Restores file states from suggestion backup snapshot directory.
    """
    sugg = db.query(AISuggestion).filter(AISuggestion.id == suggestion_id).first()
    if not sugg:
        raise HTTPException(status_code=404, detail="Suggestion not found")
        
    if sugg.status != "deployed":
        raise HTTPException(status_code=400, detail=f"Cannot roll back suggestion with status '{sugg.status}'.")

    patches = sugg.diff_content
    filenames = list(set([p["filename"] for p in patches if "filename" in p]))

    # Initialize Registry
    registry = RollbackRegistry(workspace_root="./")
    restore_ok = registry.restore_backup(suggestion_id, filenames)
    
    if restore_ok:
        # Save deployment record for rollback
        deployment = DeploymentRecord(
            project_id=sugg.project_id,
            suggestion_id=sugg.id,
            version_tag=f"v1.0.{sugg.id}-rolledback",
            snapshot_path=os.path.join(registry.snapshot_base_dir, f"suggestion_{suggestion_id}"),
            status="rolled_back",
            logs=f"Manual user rollback executed successfully for suggestion {suggestion_id}."
        )
        db.add(deployment)
        sugg.status = "rolled_back"
        db.commit()
        
        return {
            "status": "rolled_back",
            "message": "Files successfully rolled back to backup snapshot state."
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to restore backup snapshot folder during manual rollback request."
        )

@router.post("/clear")
def clear_suggestions(db: Session = Depends(get_db)):
    """Utility endpoint to reset suggestions catalog for testing."""
    db.query(AISuggestion).delete()
    db.query(DeploymentRecord).delete()
    db.commit()
    return {"message": "Suggestions ledger cleared successfully."}
