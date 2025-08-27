# Git Notion Tracker

A global git hook system that automatically logs all your commits to a Notion database. Works with **all repositories** on your machine, regardless of whether you commit from the command line or GUI tools like Fork, SourceTree, etc.

## ✨ Features

- **Universal Tracking**: Automatically tracks commits from ALL git repositories
- **GUI Compatible**: Works with Fork, SourceTree, GitHub Desktop, and other GUI clients
- **Offline Resilience**: Queues commits when offline and syncs when back online
- **Non-blocking**: Runs in background, never slows down or breaks commits
- **Cross-machine**: Easy setup across multiple machines for unified commit tracking

## 📊 What Gets Tracked

Each commit is logged to your Notion database with:
- **Repository name** (title field)
- **Commit message**
- **Full commit hash**
- **Timestamp**

## 🏗️ Notion Database Setup

1. Create a new database in Notion with these **exact** column names and types:
   - `repo` (Title) - Repository name
   - `message` (Text) - Commit message
   - `hash` (Text) - Commit hash
   - `time` (Date) - Timestamp

2. Get your Notion API token:
   - Go to [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations)
   - Create a new integration
   - Copy the "Internal Integration Token" (starts with `secret_`)

3. Get your database ID:
   - Open your database in Notion
   - Copy the URL: `https://www.notion.so/workspace/DATABASE_ID?v=...`
   - The DATABASE_ID is the 32-character string after your workspace name

4. Share the database with your integration:
   - Click "Share" on your database
   - Invite your integration (search for the integration name you created)

## 🚀 Installation

### Option 1: Automatic Installation (Recommended)

```bash
git clone <this-repo-url> git-notion-tracker
cd git-notion-tracker
./install.sh
```

### Option 2: Manual Installation

1. **Clone this repository:**
   ```bash
   git clone <this-repo-url> git-notion-tracker
   cd git-notion-tracker
   ```

2. **Install Python dependencies:**
   ```bash
   pip3 install requests
   ```

3. **Set up global git hooks directory:**
   ```bash
   mkdir -p ~/.git-hooks
   git config --global core.hooksPath ~/.git-hooks
   ```

4. **Copy hooks:**
   ```bash
   cp hooks/* ~/.git-hooks/
   chmod +x ~/.git-hooks/post-commit
   chmod +x ~/.git-hooks/send-to-notion.py
   ```

5. **Copy utility scripts:**
   ```bash
   cp scripts/* ~/.git-hooks/
   chmod +x ~/.git-hooks/*.py
   chmod +x ~/.git-hooks/*.sh
   ```

6. **Configure environment variables:**
   
   Add to your shell config file (`~/.zshrc`, `~/.bashrc`, or `~/.profile`):
   ```bash
   export NOTION_API_TOKEN="your_notion_api_token_here"
   export NOTION_DATABASE_ID="your_database_id_here"
   ```
   
   Then reload your shell:
   ```bash
   source ~/.zshrc  # or your shell config file
   ```

7. **Verify setup:**
   ```bash
   ~/.git-hooks/setup-notion.sh
   ```

## 🔧 Configuration Files

The system creates these files:
- `~/.git-hooks/post-commit` - Main git hook (runs after every commit)
- `~/.git-hooks/send-to-notion.py` - Notion API integration
- `~/.git-hooks/process-queue.py` - Queue management utility
- `~/.git-hooks/notion-config.sh` - Fallback config for GUI apps
- `~/.git-hooks/commit_queue.db` - SQLite database for offline queueing

## 📱 GUI Client Compatibility

The system automatically handles environment variables for GUI git clients by:
1. Sourcing your shell config files (`~/.zshrc`, `~/.bashrc`, `~/.profile`)
2. Using a dedicated config file (`~/.git-hooks/notion-config.sh`)
3. Providing fallback mechanisms for reliable operation

**Tested with:**
- Fork
- SourceTree  
- GitHub Desktop
- Tower
- GitKraken
- Command line git

## 🛠️ Management Commands

```bash
# Check if any commits are queued (offline commits)
python3 ~/.git-hooks/process-queue.py show

# Manually process queued commits
python3 ~/.git-hooks/process-queue.py process

# Clear the queue (if needed)
python3 ~/.git-hooks/process-queue.py clear

# Verify system setup
~/.git-hooks/setup-notion.sh
```

## 🔍 Troubleshooting

### Commits not appearing in Notion

1. **Check if hook is running:**
   ```bash
   tail ~/.git-hooks/debug.log
   ```

2. **Check for queued commits:**
   ```bash
   python3 ~/.git-hooks/process-queue.py show
   ```

3. **Verify environment variables:**
   ```bash
   ~/.git-hooks/setup-notion.sh
   ```

4. **Test manual logging:**
   ```bash
   cd any-git-repo
   python3 ~/.git-hooks/send-to-notion.py "testhash" "test message" "testrepo" "/path/to/repo"
   ```

### GUI clients not working

The system automatically handles this, but if issues persist:

1. **Check the config file exists:**
   ```bash
   cat ~/.git-hooks/notion-config.sh
   ```

2. **Update the config file:**
   ```bash
   echo 'export NOTION_API_TOKEN="your_token"' > ~/.git-hooks/notion-config.sh
   echo 'export NOTION_DATABASE_ID="your_db_id"' >> ~/.git-hooks/notion-config.sh
   chmod +x ~/.git-hooks/notion-config.sh
   ```

### Python/requests issues

```bash
# Install requests
pip3 install requests

# If using homebrew Python
/opt/homebrew/bin/pip3 install requests
```

## 🔒 Security Notes

- API tokens are stored in shell config files and a dedicated config file
- Network requests have 10-second timeouts
- All errors are handled gracefully to prevent commit failures
- Commits are queued locally if Notion is unreachable

## 📝 How It Works

1. **Global Hook**: Git calls `~/.git-hooks/post-commit` after every commit in any repository
2. **Data Extraction**: Hook extracts commit hash, message, repo name, and timestamp
3. **API Call**: Sends data to Notion API via `send-to-notion.py`
4. **Offline Handling**: If offline, commits are queued in local SQLite database
5. **Background Processing**: Hook runs in background to avoid slowing down commits
6. **Sync on Reconnect**: Queued commits are processed when back online

## 🆘 Support

If you encounter issues:

1. Check the debug log: `~/.git-hooks/debug.log`
2. Verify Notion database permissions and column names
3. Test with a simple commit from command line first
4. Ensure Python 3 and requests module are installed

## 🔄 Updates

To update the system:
1. Pull latest changes from this repository
2. Run `./install.sh` again to update scripts
3. Restart your shell or source your config files

---

**Ready to track commits across all your machines! 🎉**
