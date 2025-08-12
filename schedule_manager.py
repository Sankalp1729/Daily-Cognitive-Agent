import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from pathlib import Path
import json

logger = logging.getLogger(__name__)

class ScheduleManager:
    """Manages scheduling suggestions and datetime parsing."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.schedules_file = self.data_dir / "schedules.json"
        self.schedules = self._load_schedules()
    
    def _load_schedules(self) -> Dict[str, Any]:
        """Load existing schedules or create new one"""
        if self.schedules_file.exists():
            try:
                with open(self.schedules_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading schedules: {e}")
                return {}
        return {}
    
    def _save_schedules(self):
        """Save schedules to file"""
        try:
            with open(self.schedules_file, 'w') as f:
                json.dump(self.schedules, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving schedules: {e}")
    
    def suggest_schedule(self, user_id: str, message_text: str, 
                        task_classification: Dict[str, Any]) -> Optional[datetime]:
        """Suggest a schedule time based on message content and task type."""
        try:
            # Check if task classification already has a suggested time
            if task_classification.get('suggested_time'):
                return datetime.fromisoformat(task_classification['suggested_time'])
            
            # Extract time information from message
            suggested_time = self._extract_time_from_message(message_text)
            
            if suggested_time:
                # Store the suggestion
                if user_id not in self.schedules:
                    self.schedules[user_id] = []
                
                schedule_entry = {
                    "task_id": task_classification.get('task_id'),
                    "suggested_time": suggested_time.isoformat(),
                    "task_type": task_classification.get('task_type'),
                    "created_at": datetime.now().isoformat(),
                    "status": "suggested"
                }
                
                self.schedules[user_id].append(schedule_entry)
                self._save_schedules()
                
                logger.info(f"Suggested schedule for user {user_id}: {suggested_time}")
                return suggested_time
            
            return None
            
        except Exception as e:
            logger.error(f"Error suggesting schedule: {e}")
            return None
    
    def _extract_time_from_message(self, message_text: str) -> Optional[datetime]:
        """Extract time information from message text."""
        text_lower = message_text.lower()
        
        # Handle relative times
        if 'tomorrow' in text_lower:
            if '4 pm' in text_lower or '4pm' in text_lower:
                tomorrow = datetime.now() + timedelta(days=1)
                return tomorrow.replace(hour=16, minute=0, second=0, microsecond=0)
            elif 'morning' in text_lower:
                tomorrow = datetime.now() + timedelta(days=1)
                return tomorrow.replace(hour=9, minute=0, second=0, microsecond=0)
            elif 'afternoon' in text_lower:
                tomorrow = datetime.now() + timedelta(days=1)
                return tomorrow.replace(hour=14, minute=0, second=0, microsecond=0)
            else:
                return datetime.now() + timedelta(days=1)
        
        elif 'today' in text_lower:
            if 'evening' in text_lower:
                return datetime.now().replace(hour=18, minute=0, second=0, microsecond=0)
            elif 'afternoon' in text_lower:
                return datetime.now().replace(hour=14, minute=0, second=0, microsecond=0)
            else:
                return datetime.now() + timedelta(hours=2)  # Default to 2 hours from now
        
        elif 'next week' in text_lower:
            return datetime.now() + timedelta(weeks=1)
        
        # Handle specific times
        import re
        time_patterns = [
            r'(\d{1,2}):(\d{2})\s*(am|pm)',
            r'(\d{1,2})\s*(am|pm)',
            r'(\d{1,2}):(\d{2})'
        ]
        
        for pattern in time_patterns:
            matches = re.findall(pattern, text_lower)
            if matches:
                for match in matches:
                    try:
                        if len(match) == 3:  # HH:MM AM/PM
                            hour = int(match[0])
                            minute = int(match[1])
                            ampm = match[2]
                            
                            if ampm == 'pm' and hour != 12:
                                hour += 12
                            elif ampm == 'am' and hour == 12:
                                hour = 0
                            
                            suggested_time = datetime.now().replace(
                                hour=hour, minute=minute, second=0, microsecond=0
                            )
                            
                            # If the time has passed today, suggest tomorrow
                            if suggested_time < datetime.now():
                                suggested_time += timedelta(days=1)
                            
                            return suggested_time
                            
                    except (ValueError, TypeError):
                        continue
        
        return None
    
    def get_user_schedules(self, user_id: str) -> list:
        """Get all schedules for a user"""
        return self.schedules.get(user_id, [])
    
    def update_schedule_status(self, user_id: str, task_id: str, status: str):
        """Update the status of a schedule"""
        if user_id in self.schedules:
            for schedule in self.schedules[user_id]:
                if schedule.get('task_id') == task_id:
                    schedule['status'] = status
                    schedule['updated_at'] = datetime.now().isoformat()
                    break
            
            self._save_schedules()
    
    def cleanup_old_schedules(self, days_old: int = 30):
        """Clean up old schedule suggestions"""
        cutoff_date = datetime.now() - timedelta(days=days_old)
        cleaned_count = 0
        
        for user_id in list(self.schedules.keys()):
            original_count = len(self.schedules[user_id])
            
            self.schedules[user_id] = [
                schedule for schedule in self.schedules[user_id]
                if (schedule['status'] not in ['completed', 'cancelled'] or
                    datetime.fromisoformat(schedule['created_at']) > cutoff_date)
            ]
            
            cleaned_count += original_count - len(self.schedules[user_id])
        
        self._save_schedules()
        logger.info(f"Cleaned up {cleaned_count} old schedules")
        
        return cleaned_count
