import json
import logging
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path

logger = logging.getLogger(__name__)

class ActionLogger:
    """Logs completed actions and generates logs for Shantanu."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.actions_file = self.data_dir / "action_logs.json"
        self.actions = self._load_actions()
    
    def _load_actions(self) -> List[Dict[str, Any]]:
        """Load existing action logs or create new one"""
        if self.actions_file.exists():
            try:
                with open(self.actions_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading action logs: {e}")
                return []
        return []
    
    def _save_actions(self):
        """Save action logs to file"""
        try:
            with open(self.actions_file, 'w') as f:
                json.dump(self.actions, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving action logs: {e}")
    
    def log_action(self, user_id: str, task_id: str, action_type: str, 
                   platform: str, details: Dict[str, Any] = None) -> Dict[str, Any]:
        """Log an action for tracking and analysis."""
        action_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "task_id": task_id,
            "action_type": action_type,
            "platform": platform,
            "details": details or {},
            "log_id": f"{user_id}_{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        }
        
        self.actions.append(action_entry)
        self._save_actions()
        
        # Generate log message for Shantanu
        log_message = self._generate_log_message(action_entry)
        logger.info(log_message)
        
        return action_entry
    
    def _generate_log_message(self, action_entry: Dict[str, Any]) -> str:
        """Generate a human-readable log message for Shantanu."""
        timestamp = action_entry["timestamp"]
        user_id = action_entry["user_id"]
        action_type = action_entry["action_type"]
        platform = action_entry["platform"]
        details = action_entry.get("details", {})
        
        # Create descriptive message based on action type
        if action_type == "task_created":
            task_type = details.get("task_type", "unknown")
            scheduled = details.get("scheduled", False)
            confidence = details.get("confidence", 0)
            
            message = f"[{timestamp}] User {user_id} created {task_type} task via {platform}"
            if scheduled:
                message += " (scheduled)"
            message += f" (confidence: {confidence:.2f})"
            
        elif action_type == "status_update":
            old_status = details.get("old_status", "unknown")
            new_status = details.get("new_status", "unknown")
            message = f"[{timestamp}] User {user_id} updated task status from {old_status} to {new_status} via {platform}"
            
        elif action_type == "task_completed":
            completion_notes = details.get("completion_notes", "")
            message = f"[{timestamp}] User {user_id} completed task via {platform}"
            if completion_notes:
                message += f" - Notes: {completion_notes}"
                
        else:
            message = f"[{timestamp}] User {user_id} performed {action_type} action via {platform}"
        
        return message
    
    def get_user_actions(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent actions for a specific user"""
        user_actions = [
            action for action in self.actions 
            if action["user_id"] == user_id
        ]
        return user_actions[-limit:] if limit else user_actions
    
    def get_actions_by_type(self, action_type: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent actions of a specific type"""
        type_actions = [
            action for action in self.actions 
            if action["action_type"] == action_type
        ]
        return type_actions[-limit:] if limit else type_actions
    
    def get_actions_by_platform(self, platform: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent actions from a specific platform"""
        platform_actions = [
            action for action in self.actions 
            if action["platform"] == platform
        ]
        return platform_actions[-limit:] if limit else platform_actions
    
    def get_log_count(self) -> int:
        """Get total number of logged actions"""
        return len(self.actions)
    
    def get_recent_logs(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get logs from the last N hours"""
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        
        recent_actions = []
        for action in self.actions:
            try:
                action_time = datetime.fromisoformat(action["timestamp"]).timestamp()
                if action_time >= cutoff_time:
                    recent_actions.append(action)
            except:
                continue
        
        return recent_actions
    
    def generate_summary_report(self, user_id: str = None) -> Dict[str, Any]:
        """Generate a summary report of actions"""
        if user_id:
            actions = self.get_user_actions(user_id)
        else:
            actions = self.actions
        
        if not actions:
            return {
                "total_actions": 0,
                "action_types": {},
                "platforms": {},
                "recent_activity": []
            }
        
        # Count action types
        action_types = {}
        platforms = {}
        
        for action in actions:
            action_type = action["action_type"]
            platform = action["platform"]
            
            action_types[action_type] = action_types.get(action_type, 0) + 1
            platforms[platform] = platforms.get(platform, 0) + 1
        
        # Get recent activity (last 10 actions)
        recent_activity = actions[-10:] if len(actions) > 10 else actions
        
        return {
            "total_actions": len(actions),
            "action_types": action_types,
            "platforms": platforms,
            "recent_activity": recent_activity,
            "user_id": user_id
        }
    
    def cleanup_old_logs(self, days_old: int = 90) -> int:
        """Clean up old action logs"""
        cutoff_date = datetime.now().timestamp() - (days_old * 24 * 3600)
        original_count = len(self.actions)
        
        self.actions = [
            action for action in self.actions
            if datetime.fromisoformat(action["timestamp"]).timestamp() >= cutoff_date
        ]
        
        self._save_actions()
        
        cleaned_count = original_count - len(self.actions)
        logger.info(f"Cleaned up {cleaned_count} old action logs")
        
        return cleaned_count
