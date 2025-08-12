import re
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class TaskClassifier:
    """Classifies tasks and extracts scheduling information."""
    
    def __init__(self):
        self.task_patterns = {
            'meeting': [
                r'\b(meet|meeting|call|conference)\b',
                r'\b(schedule|arrange)\b.*\b(meeting|call)\b'
            ],
            'reminder': [
                r'\b(remind|reminder|don\'t forget)\b',
                r'\b(due|deadline|important)\b'
            ],
            'follow_up': [
                r'\b(follow up|check in|status)\b',
                r'\b(update|progress)\b'
            ],
            'task': [
                r'\b(do|complete|finish|work on)\b',
                r'\b(create|make|prepare)\b'
            ]
        }
        
        self.time_patterns = [
            r'\b(\d{1,2}):(\d{2})\s*(am|pm)\b',
            r'\b(tomorrow|today|next week)\b',
            r'\b(monday|tuesday|wednesday|thursday|friday)\b'
        ]
    
    def classify_task(self, summary_data: Dict[str, Any]) -> Dict[str, Any]:
        """Classify the task type and extract information."""
        message_text = summary_data.get('message_text', '').lower()
        summary = summary_data.get('summary', '').lower()
        
        full_text = f"{message_text} {summary}"
        
        # Determine task type
        task_type = self._determine_task_type(full_text)
        
        # Extract scheduling information
        scheduled_time = self._extract_schedule_time(full_text)
        
        # Generate task summary
        task_summary = summary_data.get('summary', f"{task_type.title()} task")
        
        return {
            'task_type': task_type,
            'task_summary': task_summary,
            'priority': 'medium',
            'confidence': 0.8,
            'requires_scheduling': scheduled_time is not None or task_type in ['meeting', 'reminder'],
            'suggested_time': scheduled_time.isoformat() if scheduled_time else None
        }
    
    def _determine_task_type(self, text: str) -> str:
        """Determine the primary task type."""
        scores = {}
        
        for task_type, patterns in self.task_patterns.items():
            score = 0
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                score += len(matches)
            scores[task_type] = score
        
        if scores:
            best_type = max(scores, key=scores.get)
            return best_type if scores[best_type] > 0 else 'general'
        
        return 'general'
    
    def _extract_schedule_time(self, text: str) -> Optional[datetime]:
        """Extract scheduling time from text."""
        try:
            for pattern in self.time_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                if matches:
                    for match in matches:
                        if isinstance(match, tuple):
                            time_str = ' '.join(match)
                        else:
                            time_str = match
                        
                        if 'tomorrow' in time_str.lower():
                            return datetime.now() + timedelta(days=1)
                        elif 'next week' in time_str.lower():
                            return datetime.now() + timedelta(weeks=1)
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting schedule time: {e}")
            return None
