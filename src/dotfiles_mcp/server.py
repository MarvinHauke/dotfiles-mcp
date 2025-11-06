"""MCP server for dotfiles management."""

from typing import Any, Dict, List

from mcp.server import Server
from mcp.types import TextContent, Tool

from .config import DotfilesConfig
from .git import GitRepo
from .tools import ContentTool, ListTool, SearchTool


class DotfilesServer:
    """MCP server for managing dotfiles with a bare git repository."""

    def __init__(self, config: DotfilesConfig):
        """Initialize the dotfiles MCP server.

        Args:
            config: Configuration for the dotfiles repository
        """
        self.app = Server("dotfiles-server")
        self.config = config
        self.git_repo = GitRepo(config)

        # Initialize tools
        self.tools = {
            "list_dotfiles": ListTool(self.git_repo),
            "get_dotfile_content": ContentTool(self.git_repo),
            "search_dotfiles": SearchTool(self.git_repo),
        }

        # Register MCP handlers
        self._register_handlers()

    def _register_handlers(self):
        """Register MCP protocol handlers."""

        @self.app.list_tools()
        async def list_tools() -> List[Tool]:
            """List all available tools."""
            return [tool.to_mcp_tool() for tool in self.tools.values()]

        @self.app.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool execution requests."""
            if name == "list_dotfiles":
                tool = self.tools["list_dotfiles"]
                files = tool.execute()
                return [tool.format_response(files)]

            elif name == "get_dotfile_content":
                filepath = arguments.get("filepath", "")
                if not filepath:
                    return [TextContent(type="text", text="Error: filepath is required")]

                tool = self.tools["get_dotfile_content"]
                content = tool.execute(filepath)
                return [tool.format_response(filepath, content)]

            elif name == "search_dotfiles":
                query = arguments.get("query", "")
                if not query:
                    return [TextContent(type="text", text="Error: query is required")]

                case_sensitive = arguments.get("case_sensitive", False)
                regex = arguments.get("regex", False)

                tool = self.tools["search_dotfiles"]
                result = tool.execute(query, case_sensitive, regex)
                return [tool.format_response(query, result)]

            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    def get_app(self) -> Server:
        """Get the MCP Server instance.

        Returns:
            Configured MCP Server
        """
        return self.app
