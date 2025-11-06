#!/usr/bin/env python3
"""
MCP Server for managing dotfiles with a bare git repository.
"""

import asyncio

from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import ServerCapabilities, ToolsCapability

from dotfiles_mcp import DotfilesConfig, DotfilesServer


async def main():
    """Initialize and run the dotfiles MCP server."""
    # Load configuration from environment or defaults
    config = DotfilesConfig.from_env()

    # Validate configuration
    if not config.validate():
        print(f"Warning: Git repository not found at {config.git_dir}", flush=True)
        print("Server will start but tools may not work correctly.", flush=True)

    # Create and configure the server
    server = DotfilesServer(config)
    app = server.get_app()

    # Run the server with stdio transport
    async with stdio_server() as (read_stream, write_stream):
        init_options = InitializationOptions(
            server_name="dotfiles-server",
            server_version="0.2.0",
            capabilities=ServerCapabilities(
                tools=ToolsCapability(list_changed=False)
            )
        )
        await app.run(read_stream, write_stream, init_options)


if __name__ == "__main__":
    asyncio.run(main())
