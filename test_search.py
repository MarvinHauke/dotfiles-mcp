#!/usr/bin/env python3
"""Quick test script for search_dotfiles function."""

import sys
sys.path.insert(0, 'src')

from main import search_dotfiles

# Test search for 'lspconfig'
results = search_dotfiles("lspconfig", case_sensitive=False, regex=False)

if not results:
    print("No matches found for 'lspconfig'")
else:
    print(f"Found {len(results)} match(es) for 'lspconfig':\n")
    for match in results:
        print(f"{match['file']}:{match['line']}: {match['content']}")
