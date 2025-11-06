"""Search dotfiles tool."""

import json
import subprocess
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from mcp.types import Tool, TextContent

from ..git import GitRepo


@dataclass
class SearchMatch:
    """Represents a single search match."""

    file: str
    line: int
    content: str


@dataclass
class SearchResult:
    """Result of a dotfiles search operation."""

    success: bool
    matches: List[SearchMatch]
    searched_files: int = 0
    missing_files: Optional[List[str]] = None
    error: Optional[str] = None
    details: Optional[str] = None


class SearchTool:
    """Tool for searching across all tracked dotfiles using ripgrep."""

    def __init__(self, git_repo: GitRepo):
        """Initialize the search tool.

        Args:
            git_repo: GitRepo instance for accessing repository
        """
        self.git_repo = git_repo

    def execute(
        self,
        query: str,
        case_sensitive: bool = False,
        regex: bool = False
    ) -> SearchResult:
        """Search for text across all tracked dotfiles.

        Args:
            query: Search query (text or regex pattern)
            case_sensitive: Whether search should be case sensitive
            regex: Whether query is a regex pattern

        Returns:
            SearchResult with matches or error information
        """
        # Build ripgrep command
        rg_args = ["rg", "--json"]

        if not case_sensitive:
            rg_args.append("-i")

        if not regex:
            rg_args.append("-F")  # Fixed string search (literal)

        # Add line numbers
        rg_args.append("--line-number")

        # Get all tracked files
        files = self.git_repo.list_tracked_files()
        if not files:
            return SearchResult(
                success=False,
                matches=[],
                error="No tracked dotfiles found",
                details="Git repository may not be accessible or no files are being tracked"
            )

        # Get paths for existing files
        full_paths = [
            str(self.git_repo.get_file_path(f))
            for f in files
            if self.git_repo.file_exists(f)
        ]

        missing_files = [
            f for f in files
            if not self.git_repo.file_exists(f)
        ]

        if not full_paths:
            return SearchResult(
                success=False,
                matches=[],
                error="No accessible dotfiles found",
                details=f"All {len(files)} tracked files are missing or inaccessible"
            )

        # Add query and files
        rg_args.append(query)
        rg_args.extend(full_paths)

        try:
            result = subprocess.run(rg_args, capture_output=True, text=True)

            # Check for ripgrep errors in stderr
            if result.returncode != 0 and result.returncode != 1:  # 1 = no matches
                return SearchResult(
                    success=False,
                    matches=[],
                    error="Ripgrep search failed",
                    details=result.stderr or f"Exit code: {result.returncode}"
                )

            # Parse ripgrep JSON output
            matches = self._parse_rg_output(result.stdout)

            return SearchResult(
                success=True,
                matches=matches,
                searched_files=len(full_paths),
                missing_files=missing_files if missing_files else None
            )

        except FileNotFoundError:
            return SearchResult(
                success=False,
                matches=[],
                error="Ripgrep not installed",
                details="Please install ripgrep (rg). On macOS: brew install ripgrep"
            )
        except Exception as e:
            return SearchResult(
                success=False,
                matches=[],
                error="Unexpected error during search",
                details=str(e)
            )

    def _parse_rg_output(self, output: str) -> List[SearchMatch]:
        """Parse ripgrep JSON output into SearchMatch objects.

        Args:
            output: Raw JSON output from ripgrep

        Returns:
            List of SearchMatch objects
        """
        matches = []
        work_tree_str = str(self.git_repo.config.work_tree)

        for line in output.strip().split("\n"):
            if not line:
                continue

            try:
                data = json.loads(line)
                if data.get("type") == "match":
                    match_data = data.get("data", {})
                    path = match_data.get("path", {}).get("text", "")

                    # Convert absolute path back to relative from work tree
                    if path.startswith(work_tree_str):
                        path = path[len(work_tree_str):].lstrip("/")

                    line_number = match_data.get("line_number")
                    line_text = match_data.get("lines", {}).get("text", "").rstrip("\n")

                    matches.append(SearchMatch(
                        file=path,
                        line=line_number,
                        content=line_text
                    ))
            except json.JSONDecodeError:
                continue

        return matches

    def to_mcp_tool(self) -> Tool:
        """Convert to MCP Tool definition.

        Returns:
            Tool schema for MCP protocol
        """
        return Tool(
            name="search_dotfiles",
            description="Search for text across all tracked dotfiles using ripgrep",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (text or regex pattern)"
                    },
                    "case_sensitive": {
                        "type": "boolean",
                        "description": "Whether search should be case sensitive",
                        "default": False
                    },
                    "regex": {
                        "type": "boolean",
                        "description": "Whether query is a regex pattern",
                        "default": False
                    }
                },
                "required": ["query"],
            },
        )

    def format_response(self, query: str, result: SearchResult) -> TextContent:
        """Format the tool response for MCP.

        Args:
            query: The search query that was used
            result: SearchResult to format

        Returns:
            TextContent with formatted response
        """
        # Handle error cases
        if not result.success:
            error_msg = f"Search failed: {result.error}"
            if result.details:
                error_msg += f"\nDetails: {result.details}"
            return TextContent(type="text", text=error_msg)

        # No matches found
        if not result.matches:
            msg = f"No matches found for '{query}'\n"
            msg += f"Searched {result.searched_files} file(s)"
            if result.missing_files:
                msg += f"\nWarning: {len(result.missing_files)} tracked file(s) are missing"
            return TextContent(type="text", text=msg)

        # Format results
        result_lines = [
            f"Found {len(result.matches)} match(es) for '{query}' in {result.searched_files} file(s):\n"
        ]

        for match in result.matches:
            result_lines.append(f"{match.file}:{match.line}: {match.content}")

        if result.missing_files:
            result_lines.append(f"\nWarning: {len(result.missing_files)} tracked file(s) are missing")

        return TextContent(type="text", text="\n".join(result_lines))
