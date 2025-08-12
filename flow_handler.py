import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging
from pathlib import Path

from context_tracker import ContextTracker
from task_classifier import TaskClassifier
from schedule_manager import ScheduleManager
from action_logger import ActionLogger

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FlowHandler:
    """Main flow handler that routes platform summaries into action pipelines."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.context_tracker = ContextTracker(data_dir)
        self.task_classifier = TaskClassifier()
        self.schedule_manager = ScheduleManager(data_dir)
        self.action_logger = ActionLogger(data_dir)
        
        # Task queue file
        self.task_queue_file = self.data_dir / "task_queue.json"
        self._load_task_queue()
        
        logger.info("FlowHandler initialized successfully")
    
    def _load_task_queue(self):
        """Load existing task queue or create new one"""
        if self.task_queue_file.exists():
            try:
                with open(self.task_queue_file, 'r') as f:
                    self.task_queue = json.load(f)
            except Exception as e:
                logger.error(f"Error loading task queue: {e}")
                self.task_queue = {}
        else:
            self.task_queue = {}
            self._save_task_queue()
    
    def _save_task_queue(self):
        """Save task queue to file"""
        try:
            with open(self.task_queue_file, 'w') as f:
                json.dump(self.task_queue, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving task queue: {e}")
    
    def process_platform_summary(self, summary_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a platform summary and route it through the action pipeline."""
        try:
            # Validate input
            required_fields = ['user_id', 'platform', 'message_text', 'timestamp', 'summary', 'type']
            missing_fields = [field for field in required_fields if field not in summary_data]
            if missing_fields:
                raise ValueError(f"Missing required fields: {missing_fields}")
            
            user_id = summary_data['user_id']
            platform = summary_data['platform']
            
            # Update context tracker
            context_update = self.context_tracker.update_context(user_id, summary_data)
            logger.info(f"Context updated for user {user_id}")
            
            # Classify task
            task_classification = self.task_classifier.classify_task(summary_data)
            logger.info(f"Task classified as: {task_classification['task_type']}")
            
            # Generate task ID
            task_id = str(uuid.uuid4())
            
            # Create task entry
            task_entry = {
                "user_id": user_id,
                "task_id": task_id,
                "platform": platform,
                "task_summary": task_classification['task_summary'],
                "task_type": task_classification['task_type'],
                "scheduled_for": None,
                "status": "pending",
                "priority": task_classification['priority'],
                "confidence": task_classification['confidence'],
                "created_at": datetime.now().isoformat(),
                "original_summary": summary_data
            }
            
            # Handle scheduling if applicable
            if task_classification['requires_scheduling']:
                scheduled_time = self.schedule_manager.suggest_schedule(
                    user_id, 
                    summary_data['message_text'],
                    task_classification
                )
                if scheduled_time:
                    task_entry['scheduled_for'] = scheduled_time.isoformat()
                    task_entry['status'] = 'scheduled'
                    logger.info(f"Task scheduled for {scheduled_time}")
            
            # Add to task queue
            if user_id not in self.task_queue:
                self.task_queue[user_id] = []
            
            self.task_queue[user_id].append(task_entry)
            self._save_task_queue()
            
            # Log action
            action_log = self.action_logger.log_action(
                user_id=user_id,
                task_id=task_id,
                action_type="task_created",
                platform=platform,
                details={
                    "task_type": task_classification['task_type'],
                    "scheduled": task_entry['scheduled_for'] is not None,
                    "confidence": task_classification['confidence']
                }
            )
            
            # Prepare response
            response = {
                "success": True,
                "task_id": task_id,
                "task_entry": task_entry,
                "context_update": context_update,
                "classification": task_classification,
                "action_log": action_log
            }
            
            logger.info(f"Successfully processed summary for user {user_id}, task {task_id}")
            return response
            
        except Exception as e:
            logger.error(f"Error processing platform summary: {e}")
            return {
                "success": False,
                "error": str(e),
                "task_id": None,
                "task_entry": None
            }
    
    def get_user_tasks(self, user_id: str, status: Optional[str] = None) -> List[Dict]:
        """Get tasks for a specific user, optionally filtered by status"""
        if user_id not in self.task_queue:
            return []
        
        tasks = self.task_queue[user_id]
        if status:
            tasks = [task for task in tasks if task['status'] == status]
        
        return tasks
    
    def update_task_status(self, user_id: str, task_id: str, new_status: str, 
                          completion_notes: Optional[str] = None) -> Dict[str, Any]:
        """Update the status of a specific task"""
        try:
            if user_id not in self.task_queue:
                raise ValueError(f"No tasks found for user {user_id}")
            
            task_found = False
            for task in self.task_queue[user_id]:
                if task['task_id'] == task_id:
                    old_status = task['status']
                    task['status'] = new_status
                    task['updated_at'] = datetime.now().isoformat()
                    
                    if completion_notes:
                        task['completion_notes'] = completion_notes
                    
                    task_found = True
                    break
            
            if not task_found:
                raise ValueError(f"Task {task_id} not found for user {user_id}")
            
            self._save_task_queue()
            
            # Log status change
            action_log = self.action_logger.log_action(
                user_id=user_id,
                task_id=task_id,
                action_type="status_update",
                platform=task.get('platform', 'unknown'),
                details={
                    "old_status": old_status,
                    "new_status": new_status,
                    "completion_notes": completion_notes
                }
            )
            
            logger.info(f"Updated task {task_id} status from {old_status} to {new_status}")
            
            return {
                "success": True,
                "task_id": task_id,
                "old_status": old_status,
                "new_status": new_status,
                "action_log": action_log
            }
            
        except Exception as e:
            logger.error(f"Error updating task status: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_user_context(self, user_id: str) -> Dict[str, Any]:
        """Get current context for a user"""
        return self.context_tracker.get_user_context(user_id)
    
    def get_system_statistics(self) -> Dict[str, Any]:
        """Get system-wide statistics"""
        total_users = len(self.task_queue)
        total_tasks = sum(len(tasks) for tasks in self.task_queue.values())
        
        # Count tasks by status
        status_counts = {}
        for user_tasks in self.task_queue.values():
            for task in user_tasks:
                status = task['status']
                status_counts[status] = status_counts.get(status, 0) + 1
        
        # Count tasks by platform
        platform_counts = {}
        for user_tasks in self.task_queue.values():
            for task in user_tasks:
                platform = task['platform']
                platform_counts[platform] = platform_counts.get(platform, 0) + 1
        
        return {
            "total_users": total_users,
            "total_tasks": total_tasks,
            "status_distribution": status_counts,
            "platform_distribution": platform_counts,
            "context_stats": self.context_tracker.get_system_stats(),
            "action_logs_count": self.action_logger.get_log_count()
        }
