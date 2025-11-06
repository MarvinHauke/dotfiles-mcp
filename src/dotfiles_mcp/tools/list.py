"""List dotfiles tool."""

from typing import List

from mcp.types import Tool, TextContent

from ..git import GitRepo


class ListTool:
    """Tool for listing all tracked dotfiles."""

    def __init__(self, git_repo: GitRepo):
        """Initialize the list tool.

        Args:
            git_repo: GitRepo instance for accessing repository
        """
        self.git_repo = git_repo

    def execute(self) -> List[str]:
        """List all files tracked by the dotfiles repository.

        Returns:
            List of file paths relative to the work tree
        """
        return self.git_repo.list_tracked_files()

    def to_mcp_tool(self) -> Tool:
        """Convert to MCP Tool definition.

        Returns:
            Tool schema for MCP protocol
        """
        return Tool(
            name="list_dotfiles",
            description="List all dotfiles managed by the repository",
            inputSchema={"type": "object", "properties": {}},
        )

    def format_response(self, files: List[str]) -> TextContent:
        """Format the tool response for MCP.

        Args:
            files: List of file paths

        Returns:
            TextContent with formatted response
        """
        if not files:
            text = "No dotfiles found or git repository not accessible."
        else:
            text = f"Found {len(files)} dotfiles:\n\n" + "\n".join(files)

        return TextContent(type="text", text=text)
