#!/usr/bin/env python3
"""
Comprehensive test for multi-platform summary processing
Tests queue creation, scheduling, and type classification for email, WhatsApp, and Instagram
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flow_handler import FlowHandler
from task_classifier import TaskClassifier
from schedule_manager import ScheduleManager
from context_tracker import ContextTracker

class MultiPlatformTester:
    """Test class for multi-platform summary processing"""
    
    def __init__(self):
        self.flow_handler = FlowHandler("test_data")
        self.test_results = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "platform_results": {
                "email": {"total": 0, "passed": 0, "failed": 0},
                "whatsapp": {"total": 0, "passed": 0, "failed": 0},
                "instagram": {"total": 0, "passed": 0, "failed": 0}
            },
            "detailed_results": []
        }
    
    def create_mock_summaries(self):
        """Create comprehensive mock summaries for all platforms"""
        current_time = datetime.now()
        
        mock_summaries = [
            # EMAIL SUMMARIES
            {
                "user_id": "test_user_1",
                "platform": "email",
                "message_text": "Subject: Urgent: Quarterly Report Due Friday\n\nHi team,\n\nPlease ensure the quarterly report is submitted by Friday 5 PM. This is critical for the board meeting next week.\n\nBest regards,\nManager",
                "timestamp": (current_time - timedelta(hours=2)).isoformat(),
                "summary": "Urgent reminder to submit quarterly report by Friday 5 PM for board meeting",
                "type": "reminder"
            },
            {
                "user_id": "test_user_1",
                "platform": "email",
                "message_text": "Subject: Meeting Request: Project Review\n\nHello,\n\nCan we schedule a meeting to review the project progress? I'm available tomorrow between 2-4 PM or Thursday morning.\n\nThanks!",
                "timestamp": (current_time - timedelta(hours=1)).isoformat(),
                "summary": "Request to schedule project review meeting tomorrow 2-4 PM or Thursday morning",
                "type": "meeting"
            },
            {
                "user_id": "test_user_2",
                "platform": "email",
                "message_text": "Subject: Invoice #12345 Payment Status\n\nHi,\n\nI'm following up on invoice #12345 which was due last week. Could you please confirm when payment will be processed?\n\nRegards,\nAccounts Team",
                "timestamp": current_time.isoformat(),
                "summary": "Follow-up on overdue invoice #12345 payment status",
                "type": "follow_up"
            },
            
            # WHATSAPP SUMMARIES
            {
                "user_id": "test_user_1",
                "platform": "whatsapp",
                "message_text": "Hey! Can you call the client at 3 PM today? They're expecting your call about the proposal.",
                "timestamp": (current_time - timedelta(minutes=30)).isoformat(),
                "summary": "Reminder to call client at 3 PM today about proposal",
                "type": "reminder"
            },
            {
                "user_id": "test_user_1",
                "platform": "whatsapp",
                "message_text": "Meeting tomorrow at 4 PM to finalize the presentation slides. Don't forget to bring your laptop!",
                "timestamp": (current_time - timedelta(minutes=15)).isoformat(),
                "summary": "Meeting scheduled for tomorrow 4 PM to finalize presentation slides",
                "type": "meeting"
            },
            {
                "user_id": "test_user_3",
                "platform": "whatsapp",
                "message_text": "I need you to create a budget spreadsheet for the new project. Can you have it ready by Friday?",
                "timestamp": current_time.isoformat(),
                "summary": "Request to create budget spreadsheet for new project by Friday",
                "type": "task"
            },
            
            # INSTAGRAM SUMMARIES
            {
                "user_id": "test_user_2",
                "platform": "instagram",
                "message_text": "Great work on the design! When can we schedule the next review session?",
                "timestamp": (current_time - timedelta(minutes=45)).isoformat(),
                "summary": "Positive feedback on design and request for next review session",
                "type": "meeting"
            },
            {
                "user_id": "test_user_1",
                "platform": "instagram",
                "message_text": "Don't forget to post the weekly update on our social media accounts!",
                "timestamp": (current_time - timedelta(minutes=20)).isoformat(),
                "summary": "Reminder to post weekly update on social media accounts",
                "type": "reminder"
            },
            {
                "user_id": "test_user_3",
                "platform": "instagram",
                "message_text": "How's the campaign going? Any updates on the performance metrics?",
                "timestamp": (current_time - timedelta(minutes=10)).isoformat(),
                "summary": "Inquiry about campaign performance and metrics updates",
                "type": "follow_up"
            }
        ]
        
        return mock_summaries
    
    def test_summary_processing(self, summary):
        """Test individual summary processing"""
        try:
            print(f"\n🧪 Testing {summary['platform'].upper()} summary:")
            print(f"   Type: {summary['type']}")
            print(f"   Summary: {summary['summary'][:60]}...")
            
            # Process the summary
            result = self.flow_handler.process_platform_summary(summary)
            
            # Validate result
            if not result['success']:
                raise Exception(f"Processing failed: {result.get('error', 'Unknown error')}")
            
            # Check required fields in response
            required_fields = ['task_id', 'task_entry', 'classification']
            for field in required_fields:
                if field not in result:
                    raise Exception(f"Missing field in response: {field}")
            
            # Validate task entry
            task_entry = result['task_entry']
            if task_entry['user_id'] != summary['user_id']:
                raise Exception(f"User ID mismatch: expected {summary['user_id']}, got {task_entry['user_id']}")
            
            if task_entry['platform'] != summary['platform']:
                raise Exception(f"Platform mismatch: expected {summary['platform']}, got {task_entry['platform']}")
            
            # Check classification
            classification = result['classification']
            if not classification.get('task_type'):
                raise Exception("No task type in classification")
            
            if classification.get('confidence', 0) < 0.1:
                raise Exception(f"Low confidence score: {classification.get('confidence')}")
            
            print(f"   ✅ PASSED - Task ID: {result['task_id']}")
            print(f"      Classified as: {classification['task_type']} (confidence: {classification.get('confidence', 'N/A')})")
            
            return True, result
            
        except Exception as e:
            print(f"   ❌ FAILED - {str(e)}")
            return False, str(e)
    
    def test_queue_creation(self, user_id):
        """Test that tasks are properly added to the queue"""
        try:
            tasks = self.flow_handler.get_user_tasks(user_id)
            if not tasks:
                raise Exception(f"No tasks found in queue for user {user_id}")
            
            print(f"   📋 Queue test: {len(tasks)} tasks found for user {user_id}")
            
            # Check task structure
            for task in tasks:
                required_fields = ['task_id', 'user_id', 'platform', 'task_type', 'status']
                for field in required_fields:
                    if field not in task:
                        raise Exception(f"Missing field in task: {field}")
            
            return True, len(tasks)
            
        except Exception as e:
            return False, str(e)
    
    def test_scheduling(self, user_id):
        """Test that scheduling works properly"""
        try:
            tasks = self.flow_handler.get_user_tasks(user_id)
            scheduled_tasks = [task for task in tasks if task.get('scheduled_for')]
            
            print(f"   📅 Scheduling test: {len(scheduled_tasks)} scheduled tasks out of {len(tasks)} total")
            
            # Check that scheduled tasks have proper scheduling info
            for task in scheduled_tasks:
                if not task.get('scheduled_for'):
                    raise Exception(f"Task {task['task_id']} marked as scheduled but no scheduled_for time")
                
                if task['status'] != 'scheduled':
                    raise Exception(f"Task {task['task_id']} has scheduled_for but status is {task['status']}")
            
            return True, len(scheduled_tasks)
            
        except Exception as e:
            return False, str(e)
    
    def test_type_classification(self, user_id):
        """Test that task type classification is working"""
        try:
            tasks = self.flow_handler.get_user_tasks(user_id)
            
            # Count different task types
            type_counts = {}
            for task in tasks:
                task_type = task.get('task_type', 'unknown')
                type_counts[task_type] = type_counts.get(task_type, 0) + 1
            
            print(f"   🏷️  Classification test: {type_counts}")
            
            # Check that we have variety in classifications
            if len(type_counts) < 2:
                raise Exception(f"Low variety in task types: {type_counts}")
            
            # Check confidence scores
            low_confidence_tasks = [task for task in tasks if task.get('confidence', 1) < 0.5]
            if len(low_confidence_tasks) > len(tasks) * 0.5:
                raise Exception(f"Too many low confidence tasks: {len(low_confidence_tasks)}/{len(tasks)}")
            
            return True, type_counts
            
        except Exception as e:
            return False, str(e)
    
    def run_comprehensive_test(self):
        """Run comprehensive test suite"""
        print("🚀 Starting Multi-Platform Summary Processing Test")
        print("=" * 60)
        
        # Create mock summaries
        mock_summaries = self.create_mock_summaries()
        
        # Process each summary
        for summary in mock_summaries:
            self.test_results["total_tests"] += 1
            platform = summary['platform']
            self.test_results["platform_results"][platform]["total"] += 1
            
            success, result = self.test_summary_processing(summary)
            
            if success:
                self.test_results["passed"] += 1
                self.test_results["platform_results"][platform]["passed"] += 1
                self.test_results["detailed_results"].append({
                    "summary": summary,
                    "result": result,
                    "status": "passed"
                })
            else:
                self.test_results["failed"] += 1
                self.test_results["platform_results"][platform]["failed"] += 1
                self.test_results["detailed_results"].append({
                    "summary": summary,
                    "result": result,
                    "status": "failed"
                })
        
        # Test queue creation for each user
        print("\n📋 Testing Queue Creation")
        print("-" * 30)
        unique_users = list(set(summary['user_id'] for summary in mock_summaries))
        
        for user_id in unique_users:
            success, result = self.test_queue_creation(user_id)
            if not success:
                print(f"   ❌ Queue creation failed for {user_id}: {result}")
        
        # Test scheduling for each user
        print("\n📅 Testing Scheduling")
        print("-" * 30)
        
        for user_id in unique_users:
            success, result = self.test_scheduling(user_id)
            if not success:
                print(f"   ❌ Scheduling failed for {user_id}: {result}")
        
        # Test type classification for each user
        print("\n🏷️  Testing Type Classification")
        print("-" * 30)
        
        for user_id in unique_users:
            success, result = self.test_type_classification(user_id)
            if not success:
                print(f"   ❌ Classification failed for {user_id}: {result}")
        
        # Print final results
        self.print_test_results()
        
        # Save detailed results
        self.save_test_results()
    
    def print_test_results(self):
        """Print comprehensive test results"""
        print("\n" + "=" * 60)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        print(f"Total Tests: {self.test_results['total_tests']}")
        print(f"Passed: {self.test_results['passed']} ✅")
        print(f"Failed: {self.test_results['failed']} ❌")
        print(f"Success Rate: {(self.test_results['passed'] / self.test_results['total_tests'] * 100):.1f}%")
        
        print("\nPlatform Breakdown:")
        for platform, stats in self.test_results["platform_results"].items():
            if stats["total"] > 0:
                success_rate = (stats["passed"] / stats["total"] * 100) if stats["total"] > 0 else 0
                print(f"  {platform.upper()}: {stats['passed']}/{stats['total']} ({success_rate:.1f}%)")
        
        if self.test_results['failed'] > 0:
            print(f"\n❌ Failed Tests:")
            for result in self.test_results['detailed_results']:
                if result['status'] == 'failed':
                    summary = result['summary']
                    print(f"  - {summary['platform']}: {summary['type']} - {result['result']}")
    
    def save_test_results(self):
        """Save detailed test results to file"""
        output_file = "test_data/multi_platform_test_results.json"
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(self.test_results, f, indent=2, default=str)
        
        print(f"\n💾 Detailed results saved to: {output_file}")

def main():
    """Main test execution"""
    tester = MultiPlatformTester()
    tester.run_comprehensive_test()

if __name__ == "__main__":
    main()
