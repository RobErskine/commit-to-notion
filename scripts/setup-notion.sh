#!/bin/bash
#
# Setup script for configuring Notion Database ID
#

echo "Git Hook Notion Integration Setup"
echo "================================="
echo ""

# Check if NOTION_API_TOKEN is set
if [ -z "$NOTION_API_TOKEN" ]; then
    echo "❌ NOTION_API_TOKEN is not set in your environment."
    echo "   Please run: source ~/.zshrc"
    exit 1
else
    echo "✅ NOTION_API_TOKEN is configured"
fi

# Check if NOTION_DATABASE_ID is set
if [ -z "$NOTION_DATABASE_ID" ]; then
    echo "⚠️  NOTION_DATABASE_ID is not set"
    echo ""
    echo "To complete the setup, you need to:"
    echo "1. Create a new database in Notion with these columns:"
    echo "   - Commit Hash (Title)"
    echo "   - Message (Text)"
    echo "   - Repository (Text)" 
    echo "   - Path (Text)"
    echo "   - Timestamp (Date)"
    echo ""
    echo "2. Get your database ID from the URL:"
    echo "   https://www.notion.so/[workspace]/[DATABASE_ID]?v=..."
    echo "   The DATABASE_ID is the 32-character string after your workspace name"
    echo ""
    echo "3. Add it to your ~/.zshrc file:"
    echo '   echo '\''export NOTION_DATABASE_ID="your_database_id_here"'\'' >> ~/.zshrc'
    echo ""
    echo "4. Reload your shell:"
    echo "   source ~/.zshrc"
    echo ""
    echo "5. Run this script again to verify the setup"
    exit 1
else
    echo "✅ NOTION_DATABASE_ID is configured: ${NOTION_DATABASE_ID:0:8}..."
fi

echo ""
echo "🎉 Setup complete! Your git hook is ready to log commits to Notion."
echo ""
echo "You can:"
echo "• Check queued commits: python3 ~/.git-hooks/process-queue.py show"
echo "• Process queue manually: python3 ~/.git-hooks/process-queue.py process"
echo "• Clear the queue: python3 ~/.git-hooks/process-queue.py clear"
