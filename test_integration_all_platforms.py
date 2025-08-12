#!/usr/bin/env python3
"""
Comprehensive Integration Test for All Platforms
Tests the complete workflow from platform summaries to task management
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
import time

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flow_handler import FlowHandler
from enhanced_email_fetcher import EnhancedEmailFetcher
from task_classifier import TaskClassifier
from schedule_manager import ScheduleManager
from context_tracker import ContextTracker

class IntegrationTester:
    """Comprehensive integration tester for all platforms"""
    
    def __init__(self):
        self.flow_handler = FlowHandler("test_data")
        self.test_results = {
            "test_start": datetime.now().isoformat(),
            "total_scenarios": 0,
            "passed": 0,
            "failed": 0,
            "platform_tests": {
                "email": {"scenarios": 0, "passed": 0, "failed": 0},
                "whatsapp": {"scenarios": 0, "passed": 0, "failed": 0},
                "instagram": {"scenarios": 0, "passed": 0, "failed": 0}
            },
            "workflow_tests": {
                "queue_creation": {"passed": 0, "failed": 0},
                "scheduling": {"passed": 0, "failed": 0},
                "classification": {"passed": 0, "failed": 0},
                "context_tracking": {"passed": 0, "failed": 0}
            },
            "detailed_results": []
        }
    
    def create_comprehensive_test_scenarios(self):
        """Create comprehensive test scenarios for all platforms"""
        current_time = datetime.now()
        
        scenarios = [
            # EMAIL SCENARIOS
            {
                "name": "Urgent Email with Deadline",
                "platform": "email",
                "data": {
                    "user_id": "test_user_1",
                    "platform": "email",
                    "message_text": "Subject: URGENT: Quarterly Report Due Friday\n\nHi team,\n\nThis is critical - the quarterly report must be submitted by Friday 5 PM. The board meeting is next week and we need this ready.\n\nPlease prioritize this above all other tasks.\n\nBest regards,\nManager",
                    "timestamp": (current_time - timedelta(hours=1)).isoformat(),
                    "summary": "Urgent email requiring quarterly report submission by Friday 5 PM for board meeting",
                    "type": "task"
                },
                "expected": {
                    "task_type": "task",
                    "priority": "high",
                    "requires_scheduling": True
                }
            },
            {
                "name": "Meeting Request Email",
                "platform": "email",
                "data": {
                    "user_id": "test_user_1",
                    "platform": "email",
                    "message_text": "Subject: Meeting Request: Project Review\n\nHello,\n\nCan we schedule a meeting to review the project progress? I'm available tomorrow between 2-4 PM or Thursday morning.\n\nPlease let me know what works best for you.\n\nThanks!",
                    "timestamp": current_time.isoformat(),
                    "summary": "Meeting request for project review tomorrow 2-4 PM or Thursday morning",
                    "type": "meeting"
                },
                "expected": {
                    "task_type": "meeting",
                    "priority": "medium",
                    "requires_scheduling": True
                }
            },
            {
                "name": "Follow-up Email",
                "platform": "email",
                "data": {
                    "user_id": "test_user_2",
                    "platform": "email",
                    "message_text": "Subject: Invoice #12345 Payment Status\n\nHi,\n\nI'm following up on invoice #12345 which was due last week. Could you please confirm when payment will be processed?\n\nThis is important for our records.\n\nRegards,\nAccounts Team",
                    "timestamp": (current_time + timedelta(minutes=30)).isoformat(),
                    "summary": "Follow-up on overdue invoice #12345 payment status",
                    "type": "follow_up"
                },
                "expected": {
                    "task_type": "follow_up",
                    "priority": "medium",
                    "requires_scheduling": False
                }
            },
            
            # WHATSAPP SCENARIOS
            {
                "name": "WhatsApp Reminder",
                "platform": "whatsapp",
                "data": {
                    "user_id": "test_user_1",
                    "platform": "whatsapp",
                    "message_text": "Hey! Can you call the client at 3 PM today? They're expecting your call about the proposal. Don't forget!",
                    "timestamp": (current_time - timedelta(minutes=45)).isoformat(),
                    "summary": "Reminder to call client at 3 PM today about proposal",
                    "type": "reminder"
                },
                "expected": {
                    "task_type": "reminder",
                    "priority": "medium",
                    "requires_scheduling": True
                }
            },
            {
                "name": "WhatsApp Meeting Confirmation",
                "platform": "whatsapp",
                "data": {
                    "user_id": "test_user_1",
                    "platform": "whatsapp",
                    "message_text": "Meeting tomorrow at 4 PM to finalize the presentation slides. Don't forget to bring your laptop! Room 302.",
                    "timestamp": (current_time - timedelta(minutes=30)).isoformat(),
                    "summary": "Meeting scheduled for tomorrow 4 PM to finalize presentation slides in Room 302",
                    "type": "meeting"
                },
                "expected": {
                    "task_type": "meeting",
                    "priority": "medium",
                    "requires_scheduling": True
                }
            },
            {
                "name": "WhatsApp Task Assignment",
                "platform": "whatsapp",
                "data": {
                    "user_id": "test_user_3",
                    "platform": "whatsapp",
                    "message_text": "I need you to create a budget spreadsheet for the new project. Can you have it ready by Friday? It's for the client presentation.",
                    "timestamp": (current_time - timedelta(minutes=15)).isoformat(),
                    "summary": "Request to create budget spreadsheet for new project by Friday for client presentation",
                    "type": "task"
                },
                "expected": {
                    "task_type": "task",
                    "priority": "medium",
                    "requires_scheduling": True
                }
            },
            
            # INSTAGRAM SCENARIOS
            {
                "name": "Instagram Feedback and Meeting Request",
                "platform": "instagram",
                "data": {
                    "user_id": "test_user_2",
                    "platform": "instagram",
                    "message_text": "Great work on the design! When can we schedule the next review session? The client loved the concept.",
                    "timestamp": (current_time - timedelta(minutes=60)).isoformat(),
                    "summary": "Positive feedback on design and request for next review session",
                    "type": "meeting"
                },
                "expected": {
                    "task_type": "meeting",
                    "priority": "medium",
                    "requires_scheduling": True
                }
            },
            {
                "name": "Instagram Social Media Reminder",
                "platform": "instagram",
                "data": {
                    "user_id": "test_user_1",
                    "platform": "instagram",
                    "message_text": "Don't forget to post the weekly update on our social media accounts! It's due today.",
                    "timestamp": (current_time - timedelta(minutes=20)).isoformat(),
                    "summary": "Reminder to post weekly update on social media accounts today",
                    "type": "reminder"
                },
                "expected": {
                    "task_type": "reminder",
                    "priority": "medium",
                    "requires_scheduling": True
                }
            },
            {
                "name": "Instagram Campaign Follow-up",
                "platform": "instagram",
                "data": {
                    "user_id": "test_user_3",
                    "platform": "instagram",
                    "message_text": "How's the campaign going? Any updates on the performance metrics? Need to report to management.",
                    "timestamp": (current_time - timedelta(minutes=10)).isoformat(),
                    "summary": "Inquiry about campaign performance and metrics updates for management report",
                    "type": "follow_up"
                },
                "expected": {
                    "task_type": "follow_up",
                    "priority": "medium",
                    "requires_scheduling": False
                }
            }
        ]
        
        return scenarios
    
    def test_scenario(self, scenario):
        """Test individual scenario"""
        try:
            print(f"\n🧪 Testing: {scenario['name']}")
            print(f"   Platform: {scenario['platform'].upper()}")
            print(f"   Expected: {scenario['expected']['task_type']} (priority: {scenario['expected']['priority']})")
            
            # Process the scenario
            result = self.flow_handler.process_platform_summary(scenario['data'])
            
            # Validate basic success
            if not result['success']:
                raise Exception(f"Processing failed: {result.get('error', 'Unknown error')}")
            
            # Validate task entry
            task_entry = result['task_entry']
            classification = result['classification']
            
            # Check expected task type
            expected_type = scenario['expected']['task_type']
            actual_type = classification.get('task_type', 'unknown')
            if actual_type != expected_type:
                raise Exception(f"Task type mismatch: expected {expected_type}, got {actual_type}")
            
            # Check priority
            expected_priority = scenario['expected']['priority']
            actual_priority = task_entry.get('priority', 'unknown')
            if actual_priority != expected_priority:
                print(f"   ⚠️  Priority mismatch: expected {expected_priority}, got {actual_priority}")
            
            # Check scheduling requirement
            expected_scheduling = scenario['expected']['requires_scheduling']
            actual_scheduling = task_entry.get('scheduled_for') is not None
            if expected_scheduling and not actual_scheduling:
                print(f"   ⚠️  Expected scheduling but none found")
            elif not expected_scheduling and actual_scheduling:
                print(f"   ⚠️  Unexpected scheduling found")
            
            # Validate confidence
            confidence = classification.get('confidence', 0)
            if confidence < 0.3:
                print(f"   ⚠️  Low confidence: {confidence}")
            
            print(f"   ✅ PASSED - Task ID: {result['task_id']}")
            print(f"      Classified as: {actual_type} (confidence: {confidence:.2f})")
            
            return True, result
            
        except Exception as e:
            print(f"   ❌ FAILED - {str(e)}")
            return False, str(e)
    
    def test_workflow_integration(self):
        """Test complete workflow integration"""
        print("\n🔄 Testing Complete Workflow Integration")
        print("=" * 50)
        
        # Test 1: Queue Creation
        print("\n📋 Testing Queue Creation...")
        try:
            users = ["test_user_1", "test_user_2", "test_user_3"]
            for user_id in users:
                tasks = self.flow_handler.get_user_tasks(user_id)
                if tasks:
                    print(f"   ✅ User {user_id}: {len(tasks)} tasks in queue")
                    self.test_results["workflow_tests"]["queue_creation"]["passed"] += 1
                else:
                    print(f"   ❌ User {user_id}: No tasks found")
                    self.test_results["workflow_tests"]["queue_creation"]["failed"] += 1
        except Exception as e:
            print(f"   ❌ Queue creation test failed: {e}")
            self.test_results["workflow_tests"]["queue_creation"]["failed"] += 1
        
        # Test 2: Scheduling
        print("\n📅 Testing Scheduling...")
        try:
            scheduled_count = 0
            total_count = 0
            for user_id in users:
                tasks = self.flow_handler.get_user_tasks(user_id)
                total_count += len(tasks)
                scheduled_tasks = [t for t in tasks if t.get('scheduled_for')]
                scheduled_count += len(scheduled_tasks)
            
            if scheduled_count > 0:
                print(f"   ✅ {scheduled_count}/{total_count} tasks scheduled")
                self.test_results["workflow_tests"]["scheduling"]["passed"] += 1
            else:
                print(f"   ❌ No tasks scheduled out of {total_count} total")
                self.test_results["workflow_tests"]["scheduling"]["failed"] += 1
        except Exception as e:
            print(f"   ❌ Scheduling test failed: {e}")
            self.test_results["workflow_tests"]["scheduling"]["failed"] += 1
        
        # Test 3: Classification Variety
        print("\n🏷️  Testing Classification Variety...")
        try:
            all_task_types = set()
            for user_id in users:
                tasks = self.flow_handler.get_user_tasks(user_id)
                for task in tasks:
                    all_task_types.add(task.get('task_type', 'unknown'))
            
            if len(all_task_types) >= 3:
                print(f"   ✅ Good variety: {all_task_types}")
                self.test_results["workflow_tests"]["classification"]["passed"] += 1
            else:
                print(f"   ⚠️  Limited variety: {all_task_types}")
                self.test_results["workflow_tests"]["classification"]["failed"] += 1
        except Exception as e:
            print(f"   ❌ Classification test failed: {e}")
            self.test_results["workflow_tests"]["classification"]["failed"] += 1
        
        # Test 4: Context Tracking
        print("\n🧠 Testing Context Tracking...")
        try:
            context_file = Path("test_data/context.json")
            if context_file.exists():
                with open(context_file, 'r') as f:
                    context_data = json.load(f)
                
                if context_data and len(context_data) > 0:
                    print(f"   ✅ Context tracking active with {len(context_data)} users")
                    self.test_results["workflow_tests"]["context_tracking"]["passed"] += 1
                else:
                    print(f"   ❌ Context tracking empty")
                    self.test_results["workflow_tests"]["context_tracking"]["failed"] += 1
            else:
                print(f"   ❌ Context file not found")
                self.test_results["workflow_tests"]["context_tracking"]["failed"] += 1
        except Exception as e:
            print(f"   ❌ Context tracking test failed: {e}")
            self.test_results["workflow_tests"]["context_tracking"]["failed"] += 1
    
    def test_email_integration(self):
        """Test email integration specifically"""
        print("\n📧 Testing Email Integration...")
        
        try:
            # Create mock email fetcher
            fetcher = EnhancedEmailFetcher()
            
            # Test email summary creation
            mock_email = {
                'message_id': 'test_email_123',
                'subject': 'Test Email Subject',
                'sender': 'test@example.com',
                'date': datetime.now().isoformat(),
                'body': 'This is a test email body for integration testing.',
                'attachments': [],
                'priority': 'medium'
            }
            
            summary = fetcher.create_summary_for_cognitive_agent(mock_email)
            
            # Validate summary format
            required_fields = ['user_id', 'platform', 'message_text', 'timestamp', 'summary', 'type']
            for field in required_fields:
                if field not in summary:
                    raise Exception(f"Missing field in email summary: {field}")
            
            if summary['platform'] != 'email':
                raise Exception(f"Platform mismatch in email summary: {summary['platform']}")
            
            print(f"   ✅ Email integration working - created summary: {summary['summary'][:50]}...")
            return True
            
        except Exception as e:
            print(f"   ❌ Email integration failed: {e}")
            return False
    
    def run_comprehensive_integration_test(self):
        """Run comprehensive integration test"""
        print("🚀 Starting Comprehensive Integration Test")
        print("=" * 60)
        
        # Create test scenarios
        scenarios = self.create_comprehensive_test_scenarios()
        
        # Test each scenario
        for scenario in scenarios:
            self.test_results["total_scenarios"] += 1
            platform = scenario['platform']
            self.test_results["platform_tests"][platform]["scenarios"] += 1
            
            success, result = self.test_scenario(scenario)
            
            if success:
                self.test_results["passed"] += 1
                self.test_results["platform_tests"][platform]["passed"] += 1
                self.test_results["detailed_results"].append({
                    "scenario": scenario,
                    "result": result,
                    "status": "passed"
                })
            else:
                self.test_results["failed"] += 1
                self.test_results["platform_tests"][platform]["failed"] += 1
                self.test_results["detailed_results"].append({
                    "scenario": scenario,
                    "result": result,
                    "status": "failed"
                })
        
        # Test workflow integration
        self.test_workflow_integration()
        
        # Test email integration
        self.test_email_integration()
        
        # Print final results
        self.print_integration_results()
        
        # Save detailed results
        self.save_integration_results()
    
    def print_integration_results(self):
        """Print comprehensive integration test results"""
        print("\n" + "=" * 60)
        print("📊 INTEGRATION TEST RESULTS")
        print("=" * 60)
        
        print(f"Total Scenarios: {self.test_results['total_scenarios']}")
        print(f"Passed: {self.test_results['passed']} ✅")
        print(f"Failed: {self.test_results['failed']} ❌")
        print(f"Success Rate: {(self.test_results['passed'] / self.test_results['total_scenarios'] * 100):.1f}%")
        
        print("\nPlatform Breakdown:")
        for platform, stats in self.test_results["platform_tests"].items():
            if stats["scenarios"] > 0:
                success_rate = (stats["passed"] / stats["scenarios"] * 100) if stats["scenarios"] > 0 else 0
                print(f"  {platform.upper()}: {stats['passed']}/{stats['scenarios']} ({success_rate:.1f}%)")
        
        print("\nWorkflow Tests:")
        for workflow, stats in self.test_results["workflow_tests"].items():
            total = stats["passed"] + stats["failed"]
            if total > 0:
                success_rate = (stats["passed"] / total * 100) if total > 0 else 0
                print(f"  {workflow.replace('_', ' ').title()}: {stats['passed']}/{total} ({success_rate:.1f}%)")
        
        if self.test_results['failed'] > 0:
            print(f"\n❌ Failed Scenarios:")
            for result in self.test_results['detailed_results']:
                if result['status'] == 'failed':
                    scenario = result['scenario']
                    print(f"  - {scenario['name']} ({scenario['platform']}): {result['result']}")
    
    def save_integration_results(self):
        """Save detailed integration test results"""
        output_file = "test_data/integration_test_results.json"
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(self.test_results, f, indent=2, default=str)
        
        print(f"\n💾 Integration results saved to: {output_file}")

def main():
    """Main integration test execution"""
    tester = IntegrationTester()
    tester.run_comprehensive_integration_test()

if __name__ == "__main__":
    main()
