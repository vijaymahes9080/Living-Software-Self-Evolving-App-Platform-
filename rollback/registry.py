import os
import shutil
import logging
from typing import List

logger = logging.getLogger(__name__)

class RollbackRegistry:
    """
    Rollback and backup registry.
    Manages snapshots of codebase files before applying modifications,
    allowing transactional restore capabilities.
    """
    def __init__(self, workspace_root: str):
        self.workspace_root = os.path.abspath(workspace_root)
        self.snapshot_base_dir = os.path.join(self.workspace_root, "rollback", "snapshots")
        os.makedirs(self.snapshot_base_dir, exist_ok=True)

    def backup_files(self, suggestion_id: int, files: List[str]) -> str:
        """
        Creates a snapshot of the listed files before refactoring.
        Returns the absolute path to the snapshot directory.
        """
        snapshot_dir = os.path.join(self.snapshot_base_dir, f"suggestion_{suggestion_id}")
        os.makedirs(snapshot_dir, exist_ok=True)

        for rel_file in files:
            src_path = os.path.abspath(os.path.join(self.workspace_root, rel_file))
            if not os.path.exists(src_path):
                logger.warning(f"RollbackRegistry: Cannot backup missing file {rel_file}")
                continue

            # Resolve target snapshot path
            dest_path = os.path.join(snapshot_dir, rel_file)
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)

            try:
                shutil.copy2(src_path, dest_path)
                logger.info(f"RollbackRegistry: Backed up {rel_file} -> {dest_path}")
            except Exception as e:
                logger.error(f"RollbackRegistry: Failed to backup {rel_file}: {e}")
                
        return snapshot_dir

    def restore_backup(self, suggestion_id: int, files: List[str]) -> bool:
        """
        Restores backup files from snapshot folder back into the workspace.
        """
        snapshot_dir = os.path.join(self.snapshot_base_dir, f"suggestion_{suggestion_id}")
        if not os.path.exists(snapshot_dir):
            logger.error(f"RollbackRegistry: Backup snapshot directory {snapshot_dir} does not exist.")
            return False

        all_restored = True
        for rel_file in files:
            snapshot_file = os.path.join(snapshot_dir, rel_file)
            dest_path = os.path.abspath(os.path.join(self.workspace_root, rel_file))

            if not os.path.exists(snapshot_file):
                logger.warning(f"RollbackRegistry: Snapshot file {snapshot_file} missing for restore.")
                continue

            try:
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                shutil.copy2(snapshot_file, dest_path)
                logger.info(f"RollbackRegistry: Restored file {rel_file} from snapshot.")
            except Exception as e:
                logger.error(f"RollbackRegistry: Failed to restore {rel_file}: {e}")
                all_restored = False
                
        return all_restored
