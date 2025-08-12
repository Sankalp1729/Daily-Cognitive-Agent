#!/usr/bin/env python3
"""
Test script for ContextFlow Integrator
Demonstrates the platform-smart cognitive agent with mock summaries
"""

import json
import logging
from datetime import datetime
from flow_handler import FlowHandler

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_test_summaries():
    """Load test summaries from JSON file"""
    try:
        with open('test_inputs/sample_summaries.json', 'r') as f:
            data = json.load(f)
            return data['summaries']
    except FileNotFoundError:
        logger.warning("Test input file not found, using default summaries")
        return create_default_summaries()

def create_default_summaries():
    """Create default test summaries if file not found"""
    return [
        {
            "user_id": "abc123",
            "platform": "whatsapp",
            "message_text": "Can we meet at 4 pm tomorrow to finalize the slides?",
            "timestamp": "2025-08-05T12:30:00Z",
            "summary": "Request for a meeting to finalize slides.",
            "type": "meeting"
        },
        {
            "user_id": "abc123",
            "platform": "email",
            "message_text": "Please don't forget to send the quarterly report by Friday. It's urgent!",
            "timestamp": "2025-08-05T14:15:00Z",
            "summary": "Reminder to send quarterly report by Friday.",
            "type": "reminder"
        },
        {
            "user_id": "def456",
            "platform": "instagram",
            "message_text": "Hey! How's the project going? Any updates?",
            "timestamp": "2025-08-05T16:45:00Z",
            "summary": "Inquiry about project status and updates.",
            "type": "follow_up"
        }
    ]

def test_flow_handler():
    """Test the flow handler with mock summaries"""
    logger.info("🚀 Starting ContextFlow Integrator Test")
    
    # Initialize flow handler
    flow_handler = FlowHandler("test_data")
    
    # Get test summaries
    test_summaries = load_test_summaries()
    
    logger.info(f"📝 Processing {len(test_summaries)} test summaries...")
    
    # Process each summary
    for i, summary in enumerate(test_summaries, 1):
        logger.info(f"\n--- Processing Summary {i} ---")
        logger.info(f"Platform: {summary['platform']}")
        logger.info(f"User: {summary['user_id']}")
        logger.info(f"Type: {summary['type']}")
        logger.info(f"Message: {summary['message_text'][:50]}...")
        
        # Process the summary
        result = flow_handler.process_platform_summary(summary)
        
        if result['success']:
            task_entry = result['task_entry']
            logger.info(f"✅ Task created successfully!")
            logger.info(f"   Task ID: {task_entry['task_id']}")
            logger.info(f"   Task Type: {task_entry['task_type']}")
            logger.info(f"   Status: {task_entry['status']}")
            logger.info(f"   Scheduled: {task_entry['scheduled_for']}")
            logger.info(f"   Priority: {task_entry['priority']}")
            logger.info(f"   Confidence: {task_entry['confidence']}")
        else:
            logger.error(f"❌ Failed to process summary: {result['error']}")
    
    # Test user context retrieval
    logger.info(f"\n--- User Context Test ---")
    for user_id in ["abc123", "def456", "ghi789", "jkl012"]:
        context = flow_handler.get_user_context(user_id)
        if context['exists']:
            logger.info(f"User {user_id}: {context['message_count']} messages")
            logger.info(f"  Platforms: {context['platforms']}")
            logger.info(f"  Types: {context['message_types']}")
        else:
            logger.info(f"User {user_id}: No context found")
    
    # Test task retrieval
    logger.info(f"\n--- Task Queue Test ---")
    for user_id in ["abc123", "def456", "ghi789", "jkl012"]:
        tasks = flow_handler.get_user_tasks(user_id)
        logger.info(f"User {user_id}: {len(tasks)} tasks")
        for task in tasks:
            logger.info(f"  - {task['task_type']}: {task['task_summary']} ({task['status']})")
    
    # Test system statistics
    logger.info(f"\n--- System Statistics ---")
    stats = flow_handler.get_system_statistics()
    logger.info(f"Total Users: {stats['total_users']}")
    logger.info(f"Total Tasks: {stats['total_tasks']}")
    logger.info(f"Status Distribution: {stats['status_distribution']}")
    logger.info(f"Platform Distribution: {stats['platform_distribution']}")
    
    # Test task status update
    logger.info(f"\n--- Task Status Update Test ---")
    user_tasks = flow_handler.get_user_tasks("abc123")
    if user_tasks:
        first_task = user_tasks[0]
        result = flow_handler.update_task_status(
            user_id="abc123",
            task_id=first_task['task_id'],
            new_status="completed",
            completion_notes="Meeting completed successfully"
        )
        if result['success']:
            logger.info(f"✅ Task status updated: {result['old_status']} -> {result['new_status']}")
        else:
            logger.error(f"❌ Failed to update task status: {result['error']}")
    
    logger.info(f"\n🎉 ContextFlow Integrator Test Completed!")

def test_task_queue_structure():
    """Test the task queue structure and output format"""
    logger.info(f"\n--- Task Queue Structure Test ---")
    
    flow_handler = FlowHandler("test_data")
    
    # Get all tasks for a user
    tasks = flow_handler.get_user_tasks("abc123")
    
    if tasks:
        logger.info(f"Task Queue Structure for user abc123:")
        for task in tasks:
            logger.info(f"Task Entry:")
            logger.info(f"  user_id: {task['user_id']}")
            logger.info(f"  task_id: {task['task_id']}")
            logger.info(f"  platform: {task['platform']}")
            logger.info(f"  task_summary: {task['task_summary']}")
            logger.info(f"  task_type: {task['task_type']}")
            logger.info(f"  scheduled_for: {task['scheduled_for']}")
            logger.info(f"  status: {task['status']}")
            logger.info(f"  priority: {task['priority']}")
            logger.info(f"  confidence: {task['confidence']}")
            logger.info(f"  created_at: {task['created_at']}")
            logger.info("")

def test_scheduling_functionality():
    """Test scheduling functionality specifically"""
    logger.info(f"\n--- Scheduling Functionality Test ---")
    
    flow_handler = FlowHandler("test_data")
    
    # Test with a message that has specific time
    time_test_summary = {
        "user_id": "test_user",
        "platform": "whatsapp",
        "message_text": "Let's meet at 2:30 pm tomorrow for the project review",
        "timestamp": "2025-08-05T10:00:00Z",
        "summary": "Meeting request for project review at 2:30 pm tomorrow.",
        "type": "meeting"
    }
    
    result = flow_handler.process_platform_summary(time_test_summary)
    if result['success']:
        task_entry = result['task_entry']
        logger.info(f"✅ Scheduled task created:")
        logger.info(f"   Task: {task_entry['task_summary']}")
        logger.info(f"   Scheduled for: {task_entry['scheduled_for']}")
        logger.info(f"   Status: {task_entry['status']}")
    else:
        logger.error(f"❌ Failed to create scheduled task: {result['error']}")

def test_error_handling():
    """Test error handling with invalid inputs"""
    logger.info(f"\n--- Error Handling Test ---")
    
    flow_handler = FlowHandler("test_data")
    
    # Test with missing required fields
    invalid_summary = {
        "user_id": "test_user",
        "platform": "whatsapp"
        # Missing required fields
    }
    
    result = flow_handler.process_platform_summary(invalid_summary)
    if not result['success']:
        logger.info(f"✅ Correctly handled invalid input: {result['error']}")
    else:
        logger.error(f"❌ Should have failed with invalid input")

if __name__ == "__main__":
    test_flow_handler()
    test_task_queue_structure()
    test_scheduling_functionality()
    test_error_handling()
