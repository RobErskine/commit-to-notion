#!/usr/bin/env python3
"""
Script to send git commit data to Notion database.
Handles offline scenarios gracefully by queuing commits for later.
"""

import os
import sys
import json
import requests
import sqlite3
import datetime
from pathlib import Path

# Configuration
NOTION_API_TOKEN = os.environ.get('NOTION_API_TOKEN')
NOTION_DATABASE_ID = os.environ.get('NOTION_DATABASE_ID')  # You'll need to set this
QUEUE_DB_PATH = Path.home() / '.git-hooks' / 'commit_queue.db'

def init_queue_db():
    """Initialize SQLite database for queuing commits when offline."""
    conn = sqlite3.connect(QUEUE_DB_PATH)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS commit_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            commit_hash TEXT,
            commit_message TEXT,
            repo_name TEXT,
            repo_path TEXT,
            timestamp TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def queue_commit(commit_hash, commit_message, repo_name, repo_path, timestamp):
    """Queue a commit for later processing when offline."""
    conn = sqlite3.connect(QUEUE_DB_PATH)
    conn.execute('''
        INSERT INTO commit_queue (commit_hash, commit_message, repo_name, repo_path, timestamp)
        VALUES (?, ?, ?, ?, ?)
    ''', (commit_hash, commit_message, repo_name, repo_path, timestamp))
    conn.commit()
    conn.close()
    print(f"[Git Hook] Commit queued for later (offline): {commit_hash[:8]}")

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

def main():
    if len(sys.argv) != 5:
        print("Usage: send-to-notion.py <commit_hash> <commit_message> <repo_name> <repo_path>")
        sys.exit(1)

    commit_hash = sys.argv[1]
    commit_message = sys.argv[2]
    repo_name = sys.argv[3]
    repo_path = sys.argv[4]
    timestamp = datetime.datetime.now().isoformat()

    # Initialize queue database
    init_queue_db()
    
    # Try to process any queued commits first
    process_queued_commits()
    
    # Try to send current commit
    if not send_to_notion(commit_hash, commit_message, repo_name, repo_path, timestamp):
        # If sending fails, queue it
        queue_commit(commit_hash, commit_message, repo_name, repo_path, timestamp)

if __name__ == '__main__':
    main()
