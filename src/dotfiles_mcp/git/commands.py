"""Git operations for dotfiles repository."""

import subprocess
from pathlib import Path
from typing import List

from ..config import DotfilesConfig


class GitRepo:
    """Handles git operations for the dotfiles bare repository."""

    def __init__(self, config: DotfilesConfig):
        """Initialize git repository handler.

        Args:
            config: Configuration with git directory and work tree paths
        """
        self.config = config

    def run_command(self, *args: str) -> subprocess.CompletedProcess:
        """Run a git command with the bare repository configuration.

        Args:
            *args: Git command arguments (e.g., 'ls-tree', '-r', 'HEAD')

        Returns:
            CompletedProcess with stdout, stderr, and return code
        """
        cmd = [
            "git",
            f"--git-dir={self.config.git_dir}",
            f"--work-tree={self.config.work_tree}",
            *args
        ]
        return subprocess.run(cmd, capture_output=True, text=True)

    def list_tracked_files(self) -> List[str]:
        """List all files tracked by the dotfiles repository.

        Returns:
            List of relative file paths from the work tree

        Raises:
            subprocess.SubprocessError: If git command fails
        """
        # Try ls-tree first (reads from git objects, most reliable)
        cmd = ["git", f"--git-dir={self.config.git_dir}", "ls-tree", "-r", "--name-only", "HEAD"]
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0 and result.stdout.strip():
            return [f.strip() for f in result.stdout.split("\n") if f.strip()]

        # Fallback: try ls-files with work-tree (for uncommitted tracked files)
        result = self.run_command("ls-files")
        if result.returncode == 0 and result.stdout.strip():
            return [f.strip() for f in result.stdout.split("\n") if f.strip()]

        return []

    def get_file_path(self, relative_path: str) -> Path:
        """Convert a relative path to an absolute path in the work tree.

        Args:
            relative_path: Path relative to work tree

        Returns:
            Absolute Path object
        """
        return self.config.work_tree / relative_path

    def file_exists(self, relative_path: str) -> bool:
        """Check if a tracked file exists in the work tree.

        Args:
            relative_path: Path relative to work tree

        Returns:
            True if file exists
        """
        return self.get_file_path(relative_path).exists()

    def get_tracked_file_paths(self) -> List[Path]:
        """Get absolute paths for all tracked files that exist.

        Returns:
            List of absolute Path objects for existing tracked files
        """
        tracked = self.list_tracked_files()
        return [
            self.get_file_path(f)
            for f in tracked
            if self.file_exists(f)
        ]
