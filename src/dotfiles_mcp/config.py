"""Configuration management for dotfiles MCP server."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class DotfilesConfig:
    """Configuration for dotfiles repository access."""

    git_dir: Path
    work_tree: Path

    @classmethod
    def from_env(cls, git_dir: Optional[str] = None, work_tree: Optional[str] = None) -> "DotfilesConfig":
        """Create configuration from environment variables or defaults.

        Args:
            git_dir: Override for git directory (defaults to DOTFILES_GIT_DIR env or ~/.cfg)
            work_tree: Override for working tree (defaults to DOTFILES_WORK_TREE env or ~)

        Returns:
            DotfilesConfig instance with resolved paths
        """
        resolved_git_dir = git_dir or os.getenv("DOTFILES_GIT_DIR", "~/.cfg")
        resolved_work_tree = work_tree or os.getenv("DOTFILES_WORK_TREE", "~")

        return cls(
            git_dir=Path(resolved_git_dir).expanduser().resolve(),
            work_tree=Path(resolved_work_tree).expanduser().resolve()
        )

    def validate(self) -> bool:
        """Check if the configuration points to valid paths.

        Returns:
            True if git_dir exists and appears to be a git repository
        """
        return self.git_dir.exists() and (self.git_dir / "HEAD").exists()
