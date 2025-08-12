#!/usr/bin/env python3
"""
Debug test to identify issues in the flow handler
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flow_handler import FlowHandler
from task_classifier import TaskClassifier

def test_simple_classification():
    """Test simple task classification"""
    print("Testing simple task classification...")
    
    classifier = TaskClassifier()
    
    test_data = {
        'user_id': 'test_user',
        'platform': 'email',
        'message_text': 'Meeting tomorrow at 4 PM',
        'timestamp': '2025-08-12T12:00:00Z',
        'summary': 'Meeting scheduled for tomorrow',
        'type': 'meeting'
    }
    
    try:
        result = classifier.classify_task(test_data)
        print(f"Classification result: {result}")
        return True
    except Exception as e:
        print(f"Classification error: {e}")
        return False

def test_flow_handler_step_by_step():
    """Test flow handler step by step"""
    print("\nTesting flow handler step by step...")
    
    flow_handler = FlowHandler("test_data")
    
    test_data = {
        'user_id': 'test_user',
        'platform': 'email',
        'message_text': 'Meeting tomorrow at 4 PM',
        'timestamp': '2025-08-12T12:00:00Z',
        'summary': 'Meeting scheduled for tomorrow',
        'type': 'meeting'
    }
    
    try:
        # Step 1: Validate input
        required_fields = ['user_id', 'platform', 'message_text', 'timestamp', 'summary', 'type']
        missing_fields = [field for field in required_fields if field not in test_data]
        if missing_fields:
            raise ValueError(f"Missing required fields: {missing_fields}")
        print("✅ Input validation passed")
        
        # Step 2: Update context
        context_update = flow_handler.context_tracker.update_context(test_data['user_id'], test_data)
        print("✅ Context update passed")
        
        # Step 3: Classify task
        task_classification = flow_handler.task_classifier.classify_task(test_data)
        print(f"✅ Task classification passed: {task_classification['task_type']}")
        
        # Step 4: Create task entry
        import uuid
        from datetime import datetime
        
        task_id = str(uuid.uuid4())
        task_entry = {
            "user_id": test_data['user_id'],
            "task_id": task_id,
            "platform": test_data['platform'],
            "task_summary": task_classification['task_summary'],
            "task_type": task_classification['task_type'],
            "scheduled_for": None,
            "status": "pending",
            "priority": task_classification['priority'],
            "confidence": task_classification['confidence'],
            "created_at": datetime.now().isoformat(),
            "original_summary": test_data
        }
        print("✅ Task entry creation passed")
        
        # Step 5: Handle scheduling
        if task_classification['requires_scheduling']:
            scheduled_time = flow_handler.schedule_manager.suggest_schedule(
                test_data['user_id'], 
                test_data['message_text'],
                task_classification
            )
            if scheduled_time:
                task_entry['scheduled_for'] = scheduled_time.isoformat()
                task_entry['status'] = 'scheduled'
                print(f"✅ Scheduling passed: {scheduled_time}")
        
        # Step 6: Add to queue
        if test_data['user_id'] not in flow_handler.task_queue:
            flow_handler.task_queue[test_data['user_id']] = []
        
        flow_handler.task_queue[test_data['user_id']].append(task_entry)
        flow_handler._save_task_queue()
        print("✅ Queue addition passed")
        
        # Step 7: Log action
        action_log = flow_handler.action_logger.log_action(
            user_id=test_data['user_id'],
            task_id=task_id,
            action_type="task_created",
            platform=test_data['platform'],
            details={
                "task_type": task_classification['task_type'],
                "scheduled": task_entry['scheduled_for'] is not None,
                "confidence": task_classification['confidence']
            }
        )
        print("✅ Action logging passed")
        
        print("✅ All steps completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error at step: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run debug tests"""
    print("🔍 Starting Debug Tests")
    print("=" * 40)
    
    # Test 1: Simple classification
    test_simple_classification()
    
    # Test 2: Flow handler step by step
    test_flow_handler_step_by_step()

if __name__ == "__main__":
    main()
