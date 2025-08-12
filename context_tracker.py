import json
import logging
from datetime import datetime
from typing import Dict, Any
from collections import Counter
from pathlib import Path

logger = logging.getLogger(__name__)

class ContextTracker:
    """Maintains context per user to track message intents and trends."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.context_file = self.data_dir / "context.json"
        self.context_data = self._load_context()
    
    def _load_context(self) -> Dict[str, Any]:
        if self.context_file.exists():
            try:
                with open(self.context_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading context: {e}")
                return {}
        return {}
    
    def _save_context(self):
        try:
            with open(self.context_file, 'w') as f:
                json.dump(self.context_data, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving context: {e}")
    
    def update_context(self, user_id: str, summary_data: Dict[str, Any]) -> Dict[str, Any]:
        if user_id not in self.context_data:
            self.context_data[user_id] = {
                "message_count": 0,
                "platforms": Counter(),
                "message_types": Counter(),
                "last_activity": None
            }
        
        user_context = self.context_data[user_id]
        user_context["message_count"] += 1
        user_context["last_activity"] = datetime.now().isoformat()
        
        platform = summary_data.get('platform', 'unknown')
        message_type = summary_data.get('type', 'unknown')
        
        # Ensure platforms and message_types are Counter objects
        if not isinstance(user_context["platforms"], Counter):
            user_context["platforms"] = Counter(user_context["platforms"])
        if not isinstance(user_context["message_types"], Counter):
            user_context["message_types"] = Counter(user_context["message_types"])
        
        user_context["platforms"][platform] += 1
        user_context["message_types"][message_type] += 1
        
        self._save_context()
        
        return {
            "user_id": user_id,
            "message_count": user_context["message_count"]
        }
    
    def get_user_context(self, user_id: str) -> Dict[str, Any]:
        if user_id not in self.context_data:
            return {"user_id": user_id, "exists": False}
        
        user_context = self.context_data[user_id]
        
        # Ensure platforms and message_types are Counter objects for conversion
        platforms = user_context["platforms"]
        message_types = user_context["message_types"]
        
        if not isinstance(platforms, Counter):
            platforms = Counter(platforms)
        if not isinstance(message_types, Counter):
            message_types = Counter(message_types)
        
        return {
            "user_id": user_id,
            "exists": True,
            "message_count": user_context["message_count"],
            "platforms": dict(platforms),
            "message_types": dict(message_types),
            "last_activity": user_context["last_activity"]
        }
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system-wide context statistics"""
        total_users = len(self.context_data)
        total_messages = sum(user["message_count"] for user in self.context_data.values())
        
        # Aggregate platform stats
        all_platforms = Counter()
        all_types = Counter()
        
        for user_context in self.context_data.values():
            # Ensure Counter objects
            platforms = user_context["platforms"]
            message_types = user_context["message_types"]
            
            if not isinstance(platforms, Counter):
                platforms = Counter(platforms)
            if not isinstance(message_types, Counter):
                message_types = Counter(message_types)
            
            all_platforms.update(platforms)
            all_types.update(message_types)
        
        return {
            "total_users": total_users,
            "total_messages": total_messages,
            "avg_messages_per_user": total_users if total_users > 0 else 0,
            "top_platforms": dict(all_platforms.most_common(5)),
            "top_message_types": dict(all_types.most_common(5))
        }
