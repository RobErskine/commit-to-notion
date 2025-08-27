# Changelog

All notable changes to git-notion-tracker will be documented in this file.

## [1.0.0] - 2025-08-20

### Added
- Initial release of git-notion-tracker
- Global git hook system for tracking commits to Notion
- Automatic post-commit hook that runs after every commit
- Notion API integration with offline queueing
- GUI client compatibility (Fork, SourceTree, etc.)
- Automated installation script (`install.sh`)
- Comprehensive setup verification (`verify-setup.sh`)
- Queue management utilities
- Debug logging for troubleshooting
- Template configuration file
- Cross-machine setup capabilities

### Features
- **Universal Tracking**: Works with ALL git repositories
- **Offline Resilience**: Queues commits when offline, syncs when back online  
- **GUI Compatible**: Environment variable handling for GUI git clients
- **Non-blocking**: Background processing never slows down commits
- **Secure**: Graceful error handling prevents commit failures

### Files
- `hooks/post-commit` - Main git hook
- `hooks/send-to-notion.py` - Notion API integration
- `scripts/process-queue.py` - Queue management
- `scripts/setup-notion.sh` - Setup verification
- `install.sh` - Automated installer
- `verify-setup.sh` - Setup verification
- `notion-config.template.sh` - Configuration template
