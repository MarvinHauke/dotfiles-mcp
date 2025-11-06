"""Dotfiles MCP Server package."""

from .config import DotfilesConfig
from .git import GitRepo
from .server import DotfilesServer

__version__ = "0.2.0"

__all__ = ["DotfilesConfig", "GitRepo", "DotfilesServer"]
