"""Get dotfile content tool."""

from mcp.types import Tool, TextContent

from ..git import GitRepo


class ContentTool:
    """Tool for retrieving content of a specific dotfile."""

    def __init__(self, git_repo: GitRepo):
        """Initialize the content tool.

        Args:
            git_repo: GitRepo instance for accessing repository
        """
        self.git_repo = git_repo

    def execute(self, filepath: str) -> str:
        """Get the content of a specific dotfile.

        Args:
            filepath: Path to the file relative to work tree

        Returns:
            File content as string, or error message
        """
        full_path = self.git_repo.get_file_path(filepath)

        if not full_path.exists():
            return f"File not found: {filepath}"

        try:
            return full_path.read_text(encoding="utf-8")
        except Exception as e:
            return f"Error reading file: {str(e)}"

    def to_mcp_tool(self) -> Tool:
        """Convert to MCP Tool definition.

        Returns:
            Tool schema for MCP protocol
        """
        return Tool(
            name="get_dotfile_content",
            description="Get the content of a specific dotfile",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to the dotfile"
                    }
                },
                "required": ["filepath"],
            },
        )

    def format_response(self, filepath: str, content: str) -> TextContent:
        """Format the tool response for MCP.

        Args:
            filepath: Path that was requested
            content: File content or error message

        Returns:
            TextContent with formatted response
        """
        return TextContent(
            type="text",
            text=f"Content of {filepath}:\n\n{content}"
        )
