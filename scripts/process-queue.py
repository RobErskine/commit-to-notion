#!/usr/bin/env python3
"""
Utility script to manage the commit queue.
Use this to manually process queued commits or check queue status.
"""

import os
import sys
import sqlite3
import requests
import datetime
from pathlib import Path

# Configuration - copied from send-to-notion.py
NOTION_API_TOKEN = os.environ.get('NOTION_API_TOKEN')
NOTION_DATABASE_ID = os.environ.get('NOTION_DATABASE_ID')
QUEUE_DB_PATH = Path.home() / '.git-hooks' / 'commit_queue.db'

def send_to_notion(commit_hash, commit_message, repo_name, repo_path, timestamp):
    """Send commit data to Notion database."""
    if not NOTION_API_TOKEN:
        print("[Git Hook] Warning: NOTION_API_TOKEN not set")
        return False
    
    if not NOTION_DATABASE_ID:
        print("[Git Hook] Warning: NOTION_DATABASE_ID not set")
        return False

    headers = {
        'Authorization': f'Bearer {NOTION_API_TOKEN}',
        'Content-Type': 'application/json',
        'Notion-Version': '2022-06-28'
    }

    data = {
        'parent': {'database_id': NOTION_DATABASE_ID},
        'properties': {
            'repo': {
                'title': [{'text': {'content': repo_name}}]
            },
            'message': {
                'rich_text': [{'text': {'content': commit_message}}]
            },
            'hash': {
                'rich_text': [{'text': {'content': commit_hash}}]
            },
            'time': {
                'date': {'start': timestamp}
            }
        }
    }

    try:
        response = requests.post(
            'https://api.notion.com/v1/pages',
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"[Git Hook] Commit logged to Notion: {commit_hash[:8]}")
            return True
        else:
            print(f"[Git Hook] Notion API error: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"[Git Hook] Network error (will queue): {e}")
        return False

def process_queued_commits():
    """Process any queued commits when back online."""
    if not QUEUE_DB_PATH.exists():
        return

    conn = sqlite3.connect(QUEUE_DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM commit_queue ORDER BY created_at')
    queued_commits = cursor.fetchall()
    
    if not queued_commits:
        conn.close()
        return

    print(f"[Git Hook] Processing {len(queued_commits)} queued commits...")
    
    processed_ids = []
    for row in queued_commits:
        commit_id, commit_hash, commit_message, repo_name, repo_path, timestamp, _ = row
        
        if send_to_notion(commit_hash, commit_message, repo_name, repo_path, timestamp):
            processed_ids.append(commit_id)
        else:
            break  # Stop processing if we're still offline
    
    # Remove successfully processed commits
    if processed_ids:
        placeholders = ','.join('?' * len(processed_ids))
        conn.execute(f'DELETE FROM commit_queue WHERE id IN ({placeholders})', processed_ids)
        conn.commit()
        print(f"[Git Hook] Processed {len(processed_ids)} queued commits")
    
    conn.close()

def show_queue():
    """Display the current commit queue."""
    if not QUEUE_DB_PATH.exists():
        print("No queue database found.")
        return

    conn = sqlite3.connect(QUEUE_DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM commit_queue')
    count = cursor.fetchone()[0]
    
    if count == 0:
        print("Queue is empty.")
        conn.close()
        return
    
    print(f"Queue contains {count} commits:")
    print("-" * 80)
    
    cursor.execute('SELECT * FROM commit_queue ORDER BY created_at')
    for row in cursor.fetchall():
        commit_id, commit_hash, commit_message, repo_name, repo_path, timestamp, created_at = row
        print(f"ID: {commit_id}")
        print(f"Hash: {commit_hash[:8]}")
        print(f"Message: {commit_message[:60]}{'...' if len(commit_message) > 60 else ''}")
        print(f"Repo: {repo_name}")
        print(f"Queued: {created_at}")
        print("-" * 40)
    
    conn.close()

def clear_queue():
    """Clear all queued commits."""
    if not QUEUE_DB_PATH.exists():
        print("No queue database found.")
        return
    
    conn = sqlite3.connect(QUEUE_DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM commit_queue')
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    
    print(f"Cleared {deleted} commits from queue.")

def main():
    if len(sys.argv) < 2:
        print("Usage: process-queue.py [show|process|clear]")
        print("  show    - Display queued commits")
        print("  process - Process queued commits")  
        print("  clear   - Clear all queued commits")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == 'show':
        show_queue()
    elif command == 'process':
        process_queued_commits()
    elif command == 'clear':
        clear_queue()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

if __name__ == '__main__':
    main()
