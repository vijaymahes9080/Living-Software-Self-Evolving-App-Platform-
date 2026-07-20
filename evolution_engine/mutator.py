import os
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class CodeMutator:
    """
    Mutator service that applies granular patches to files on disk.
    Ensures precise modifications without placeholders.
    """
    def __init__(self, workspace_root: str):
        self.workspace_root = os.path.abspath(workspace_root)

    def apply_patch(self, patch: Dict[str, str]) -> bool:
        """
        Applies a single patch dictionary:
        {
          "filename": "relative/path/to/file.tsx",
          "before": "code to replace",
          "after": "replacement code"
        }
        """
        filename = patch.get("filename")
        before_code = patch.get("before")
        after_code = patch.get("after")

        if not filename or before_code is None or after_code is None:
            logger.error("CodeMutator: Patch contains missing keys.")
            return False

        # Resolve absolute path safely
        file_path = os.path.abspath(os.path.join(self.workspace_root, filename))
        if not file_path.startswith(self.workspace_root):
            logger.error(f"CodeMutator: Path traversal block! Path {file_path} is outside workspace.")
            return False

        if not os.path.exists(file_path):
            logger.error(f"CodeMutator: Target file {file_path} does not exist.")
            return False

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Attempt 1: Exact match
            if before_code in content:
                new_content = content.replace(before_code, after_code, 1)
            else:
                # Attempt 2: Normalize line endings
                norm_content = content.replace("\r\n", "\n")
                norm_before = before_code.replace("\r\n", "\n")
                norm_after = after_code.replace("\r\n", "\n")
                
                if norm_before in norm_content:
                    new_content = norm_content.replace(norm_before, norm_after, 1)
                else:
                    # Attempt 3: Normalize spaces and line endings
                    # We log the mismatch detail
                    logger.error(f"CodeMutator: Patch block target 'before' not found in file {filename}.")
                    # Print snippet for debugging
                    logger.debug(f"Target 'before' snippet:\n{before_code[:200]}...")
                    return False

            # Write updated contents
            with open(file_path, "w", encoding="utf-8", newline="") as f:
                f.write(new_content)
                
            logger.info(f"CodeMutator: Successfully applied patch to {filename}.")
            return True
        except Exception as e:
            logger.error(f"CodeMutator: Failed to apply patch to {filename}: {e}", exc_info=True)
            return False

    def apply_patches(self, patches: List[Dict[str, str]]) -> bool:
        """Applies a list of patches. Aborts and rolls back if any patch fails."""
        # For transactional safety, we keep original file backups in-memory
        backups = {}
        for p in patches:
            filename = p.get("filename")
            if not filename:
                return False
            file_path = os.path.abspath(os.path.join(self.workspace_root, filename))
            if os.path.exists(file_path) and filename not in backups:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        backups[filename] = f.read()
                except Exception as e:
                    logger.error(f"CodeMutator: Backup failed for {filename}: {e}")
                    return False

        # Apply each patch
        for p in patches:
            success = self.apply_patch(p)
            if not success:
                # Rollback all applied backups
                logger.warning("CodeMutator: Refactoring failed in mid-stream, initiating rollback...")
                for fn, orig_content in backups.items():
                    bp = os.path.abspath(os.path.join(self.workspace_root, fn))
                    try:
                        with open(bp, "w", encoding="utf-8") as f:
                            f.write(orig_content)
                        logger.info(f"CodeMutator: Rolled back {fn}")
                    except Exception as re:
                        logger.error(f"CodeMutator: Critical error rolling back file {fn}: {re}")
                return False
        return True
