#!/bin/bash
#
# Git Notion Tracker Installation Script
# Automatically sets up global git hooks for Notion commit tracking
#

set -e  # Exit on any error

echo "🚀 Git Notion Tracker Installation"
echo "=================================="
echo ""

# Check if we're in the right directory
if [[ ! -f "README.md" ]] || [[ ! -d "hooks" ]] || [[ ! -d "scripts" ]]; then
    echo "❌ Please run this script from the git-notion-tracker directory"
    echo "   Example: cd git-notion-tracker && ./install.sh"
    exit 1
fi

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found"
    echo "   Please install Python 3 first"
    exit 1
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install requests --user
else
    echo "⚠️  pip3 not found, you may need to install the 'requests' module manually"
fi

# Set up global git hooks directory
echo "🔧 Setting up global git hooks..."
mkdir -p ~/.git-hooks
git config --global core.hooksPath ~/.git-hooks

# Copy hook files
echo "📂 Copying hook files..."
cp hooks/* ~/.git-hooks/
chmod +x ~/.git-hooks/post-commit
chmod +x ~/.git-hooks/send-to-notion.py

# Copy utility scripts
echo "🛠️  Copying utility scripts..."
cp scripts/* ~/.git-hooks/
chmod +x ~/.git-hooks/*.py
chmod +x ~/.git-hooks/*.sh

# Check for existing environment variables
if [[ -n "$NOTION_API_TOKEN" ]] && [[ -n "$NOTION_DATABASE_ID" ]]; then
    echo "✅ Environment variables already configured"
    
    # Create the config file for GUI apps
    echo "🔧 Creating config file for GUI compatibility..."
    cat > ~/.git-hooks/notion-config.sh << EOF
#!/bin/bash
#
# Notion configuration for git hooks
# This file contains environment variables needed for Notion integration
#

export NOTION_API_TOKEN="$NOTION_API_TOKEN"
export NOTION_DATABASE_ID="$NOTION_DATABASE_ID"
EOF
    chmod +x ~/.git-hooks/notion-config.sh
    
else
    echo "⚠️  Environment variables not found"
    echo ""
    echo "You need to configure your Notion credentials:"
    echo ""
    read -p "Enter your Notion API Token: " notion_token
    read -p "Enter your Notion Database ID: " notion_db_id
    
    if [[ -z "$notion_token" ]] || [[ -z "$notion_db_id" ]]; then
        echo "❌ Both token and database ID are required"
        exit 1
    fi
    
    # Determine shell config file
    if [[ "$SHELL" == *"zsh"* ]]; then
        SHELL_CONFIG="$HOME/.zshrc"
    elif [[ "$SHELL" == *"bash"* ]]; then
        SHELL_CONFIG="$HOME/.bashrc"
    else
        SHELL_CONFIG="$HOME/.profile"
    fi
    
    # Add to shell config
    echo "" >> "$SHELL_CONFIG"
    echo "# Git Notion Tracker Configuration" >> "$SHELL_CONFIG"
    echo "export NOTION_API_TOKEN=\"$notion_token\"" >> "$SHELL_CONFIG"
    echo "export NOTION_DATABASE_ID=\"$notion_db_id\"" >> "$SHELL_CONFIG"
    
    # Create config file for GUI apps
    cat > ~/.git-hooks/notion-config.sh << EOF
#!/bin/bash
#
# Notion configuration for git hooks
# This file contains environment variables needed for Notion integration
#

export NOTION_API_TOKEN="$notion_token"
export NOTION_DATABASE_ID="$notion_db_id"
EOF
    chmod +x ~/.git-hooks/notion-config.sh
    
    echo "✅ Configuration added to $SHELL_CONFIG"
    echo "💡 Run 'source $SHELL_CONFIG' or restart your terminal"
fi

echo ""
echo "🎉 Installation Complete!"
echo ""
echo "📋 What was installed:"
echo "  • Global git hooks configured"
echo "  • Post-commit hook: ~/.git-hooks/post-commit"
echo "  • Notion integration: ~/.git-hooks/send-to-notion.py"
echo "  • Queue manager: ~/.git-hooks/process-queue.py"
echo "  • Setup script: ~/.git-hooks/setup-notion.sh"
echo "  • GUI config: ~/.git-hooks/notion-config.sh"
echo ""
echo "🛠️  Management commands:"
echo "  • Check setup: ~/.git-hooks/setup-notion.sh"
echo "  • View queue: python3 ~/.git-hooks/process-queue.py show"
echo "  • Process queue: python3 ~/.git-hooks/process-queue.py process"
echo ""
echo "🚀 Ready! All future commits will be tracked in Notion."
echo "   Make a test commit to verify everything works!"
echo ""
