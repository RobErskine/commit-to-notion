#!/bin/bash
#
# Quick verification script to test if git-notion-tracker is working
#

echo "🔍 Git Notion Tracker Verification"
echo "=================================="
echo ""

# Check if global hooks are configured
HOOKS_PATH=$(git config --global core.hooksPath)
if [[ -n "$HOOKS_PATH" ]]; then
    echo "✅ Global hooks path: $HOOKS_PATH"
else
    echo "❌ Global hooks path not configured"
    exit 1
fi

# Check if post-commit hook exists
if [[ -f "$HOOKS_PATH/post-commit" ]]; then
    echo "✅ Post-commit hook exists"
else
    echo "❌ Post-commit hook not found at $HOOKS_PATH/post-commit"
    exit 1
fi

# Check if hook is executable
if [[ -x "$HOOKS_PATH/post-commit" ]]; then
    echo "✅ Post-commit hook is executable"
else
    echo "❌ Post-commit hook is not executable"
    exit 1
fi

# Check Python and requests
if command -v python3 &> /dev/null; then
    echo "✅ Python 3 is available"
else
    echo "❌ Python 3 not found"
    exit 1
fi

if python3 -c "import requests" 2>/dev/null; then
    echo "✅ Python requests module is available"
else
    echo "❌ Python requests module not found"
    echo "   Run: pip3 install requests --user"
    exit 1
fi

# Test environment variables (source config files like the hook does)
if [ -f ~/.zshrc ]; then
    source ~/.zshrc 2>/dev/null || true
fi
if [ -f ~/.bashrc ]; then
    source ~/.bashrc 2>/dev/null || true
fi
if [ -f ~/.profile ]; then
    source ~/.profile 2>/dev/null || true
fi
if [ -f ~/.git-hooks/notion-config.sh ]; then
    source ~/.git-hooks/notion-config.sh 2>/dev/null || true
fi

if [[ -n "$NOTION_API_TOKEN" ]]; then
    echo "✅ NOTION_API_TOKEN is configured"
else
    echo "❌ NOTION_API_TOKEN not found"
    exit 1
fi

if [[ -n "$NOTION_DATABASE_ID" ]]; then
    echo "✅ NOTION_DATABASE_ID is configured"
else
    echo "❌ NOTION_DATABASE_ID not found"
    exit 1
fi

echo ""
echo "🎉 All checks passed! Your git-notion-tracker is ready."
echo ""
echo "📝 To test:"
echo "  1. Make a commit in any git repository"
echo "  2. Check your Notion database for the new entry"
echo "  3. If offline, commits will be queued and sent when back online"
echo ""
