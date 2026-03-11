import logging
import os
from datetime import datetime

os.makedirs("/app/logs", exist_ok=True)
LOG_FILE = "/app/logs/bot_activity.log"

def log_activity(user_id: int, username: str, incoming: str, outgoing: str):
    timestamp = datetime.now().isoformat()
    username_str = f"@{username}" if username else "NoUsername"
    
    # Clean up newlines for single-line logging
    incoming = incoming.replace('\n', ' ') if incoming else "None"
    outgoing = outgoing.replace('\n', ' ')[:200] + ("..." if len(outgoing) > 200 else "")
    
    log_line = f"[{timestamp}] User: {user_id} ({username_str}) | In: {incoming} | Out: {outgoing}\n"
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        logging.error(f"Failed to write to log file: {e}")
