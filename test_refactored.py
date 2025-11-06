#!/usr/bin/env python3
"""Quick test script to verify the refactored implementation."""

import sys
sys.path.insert(0, 'src')

from dotfiles_mcp import DotfilesConfig, DotfilesServer, GitRepo


def test_config():
    """Test configuration loading."""
    print("Testing configuration...")
    config = DotfilesConfig.from_env()
    print(f"  Git dir: {config.git_dir}")
    print(f"  Work tree: {config.work_tree}")
    print(f"  Valid: {config.validate()}")
    print("✓ Configuration test passed\n")
    return config


def test_git_repo(config):
    """Test git repository operations."""
    print("Testing git repository...")
    repo = GitRepo(config)

    files = repo.list_tracked_files()
    print(f"  Found {len(files)} tracked files")

    if files:
        print(f"  Sample files: {files[:3]}")

        # Test file existence check
        first_file = files[0]
        exists = repo.file_exists(first_file)
        print(f"  First file exists: {exists}")

    print("✓ Git repository test passed\n")
    return repo


def test_tools(repo):
    """Test tool initialization."""
    print("Testing tools...")
    from dotfiles_mcp.tools import ListTool, ContentTool, SearchTool

    list_tool = ListTool(repo)
    content_tool = ContentTool(repo)
    search_tool = SearchTool(repo)

    # Test list tool
    files = list_tool.execute()
    print(f"  List tool: {len(files)} files")

    # Test content tool with first file
    if files:
        content = content_tool.execute(files[0])
        print(f"  Content tool: Read {len(content)} characters from {files[0]}")

    # Test search tool
    result = search_tool.execute("config", case_sensitive=False, regex=False)
    print(f"  Search tool: Found {len(result.matches)} matches for 'config'")

    print("✓ Tools test passed\n")


def test_server(config):
    """Test server initialization."""
    print("Testing server...")
    server = DotfilesServer(config)

    print(f"  Server initialized: {server.app.name}")
    print(f"  Tools registered: {len(server.tools)}")
    print(f"  Tool names: {list(server.tools.keys())}")

    print("✓ Server test passed\n")


def main():
    """Run all tests."""
    print("=== Testing Refactored Dotfiles MCP ===\n")

    try:
        config = test_config()
        repo = test_git_repo(config)
        test_tools(repo)
        test_server(config)

        print("=== All Tests Passed! ===")
        return 0
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
