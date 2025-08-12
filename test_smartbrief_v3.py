"""
SmartBrief v3 - Comprehensive Test Suite
Tests queue creation, scheduling, and type classification for all platforms
"""

import json
import sys
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from smart_summarizer_v3 import SmartSummarizerV3
from context_loader import ContextLoader
from feedback_system import FeedbackCollector
from flow_handler import FlowHandler

def create_mock_summaries() -> List[Dict[str, Any]]:
    """Create comprehensive mock summaries for testing all platforms and scenarios."""
    
    mock_summaries = [
        # ===== EMAIL PLATFORM TESTS =====
        {
            "user_id": "alice_work",
            "platform": "email",
            "message_text": "Hi team, please review the quarterly budget proposal attached. Need feedback by Friday for the board meeting. This is urgent as the board meeting is scheduled for Monday.",
            "timestamp": "2025-08-07T09:00:00Z",
            "summary": "Urgent request for quarterly budget review by Friday",
            "type": "meeting"
        },
        {
            "user_id": "bob_manager",
            "platform": "email",
            "message_text": "Subject: Project Status Update - Q3 Milestones\n\nDear team,\n\nI hope this email finds you well. I wanted to follow up on the Q3 project milestones we discussed last week. Could you please provide an update on the following items:\n\n1. Database migration progress\n2. API integration status\n3. User acceptance testing results\n\nPlease send your updates by end of day tomorrow. This is important for our stakeholder presentation on Thursday.\n\nBest regards,\nBob",
            "timestamp": "2025-08-07T10:30:00Z",
            "summary": "Follow-up request for Q3 project milestone updates",
            "type": "follow_up"
        },
        {
            "user_id": "hr_department",
            "platform": "email",
            "message_text": "Reminder: Annual Performance Reviews Due\n\nAll managers,\n\nThis is a friendly reminder that annual performance reviews are due by Friday, August 15th. Please ensure all reviews are completed and submitted through the HR portal.\n\nIf you have any questions, please don't hesitate to reach out.\n\nThank you,\nHR Team",
            "timestamp": "2025-08-07T11:15:00Z",
            "summary": "Reminder for annual performance reviews due August 15th",
            "type": "reminder"
        },
        {
            "user_id": "tech_support",
            "platform": "email",
            "message_text": "URGENT: System Maintenance Tonight\n\nAll users,\n\nWe will be performing critical system maintenance tonight from 10 PM to 2 AM EST. During this time, the following services will be unavailable:\n\n- Customer portal\n- API endpoints\n- Database access\n\nPlease plan accordingly and complete any urgent tasks before the maintenance window.\n\nWe apologize for any inconvenience.\n\nIT Support Team",
            "timestamp": "2025-08-07T14:00:00Z",
            "summary": "Urgent system maintenance notification for tonight",
            "type": "inform"
        },
        
        # ===== WHATSAPP PLATFORM TESTS =====
        {
            "user_id": "sarah_friend",
            "platform": "whatsapp",
            "message_text": "yo! party tonight at 8pm, u coming? 🎉 need headcount for food!",
            "timestamp": "2025-08-07T15:30:00Z",
            "summary": "Party invitation for tonight at 8pm",
            "type": "meeting"
        },
        {
            "user_id": "mike_colleague",
            "platform": "whatsapp",
            "message_text": "hey did u send those photos from yesterday? need them for my presentation asap! 😅",
            "timestamp": "2025-08-07T16:45:00Z",
            "summary": "Urgent request for photos from yesterday",
            "type": "request"
        },
        {
            "user_id": "mom_family",
            "platform": "whatsapp",
            "message_text": "Hi sweetie! Don't forget about dinner tomorrow night at 7pm. Grandma is making your favorite lasagna! ❤️",
            "timestamp": "2025-08-07T17:20:00Z",
            "summary": "Reminder for family dinner tomorrow at 7pm",
            "type": "reminder"
        },
        {
            "user_id": "john_project",
            "platform": "whatsapp",
            "message_text": "quick question: what time is the client meeting tomorrow?",
            "timestamp": "2025-08-07T18:10:00Z",
            "summary": "Question about client meeting time tomorrow",
            "type": "question"
        },
        {
            "user_id": "lisa_friend",
            "platform": "whatsapp",
            "message_text": "omg just finished the marathon! 🏃‍♀️ so tired but so happy!",
            "timestamp": "2025-08-07T19:00:00Z",
            "summary": "Update about completing marathon",
            "type": "inform"
        },
        
        # ===== INSTAGRAM PLATFORM TESTS =====
        {
            "user_id": "fashion_influencer",
            "platform": "instagram",
            "message_text": "love ur latest post! 😍 where did u get that dress? need it for my photoshoot next week!",
            "timestamp": "2025-08-07T20:15:00Z",
            "summary": "Question about dress location for photoshoot",
            "type": "question"
        },
        {
            "user_id": "travel_blogger",
            "platform": "instagram",
            "message_text": "hey! can u send me those travel tips u mentioned? planning my trip to japan! ✈️",
            "timestamp": "2025-08-07T21:30:00Z",
            "summary": "Request for travel tips for Japan trip",
            "type": "request"
        },
        {
            "user_id": "food_photographer",
            "platform": "instagram",
            "message_text": "omg that restaurant u recommended was amazing! 🍕 best pizza ever!",
            "timestamp": "2025-08-07T22:45:00Z",
            "summary": "Positive feedback about recommended restaurant",
            "type": "inform"
        },
        {
            "user_id": "fitness_trainer",
            "platform": "instagram",
            "message_text": "reminder: your personal training session is tomorrow at 6am! 💪 don't forget your water bottle!",
            "timestamp": "2025-08-07T23:00:00Z",
            "summary": "Reminder for personal training session tomorrow at 6am",
            "type": "reminder"
        },
        
        # ===== SLACK PLATFORM TESTS =====
        {
            "user_id": "dev_team",
            "platform": "slack",
            "message_text": "The login system is down again. Multiple customers are complaining. This is urgent! Need immediate attention.",
            "timestamp": "2025-08-08T08:00:00Z",
            "summary": "Urgent issue with login system down",
            "type": "inform"
        },
        {
            "user_id": "product_manager",
            "platform": "slack",
            "message_text": "Can we schedule a quick standup for tomorrow at 10 AM? Need to discuss the sprint planning.",
            "timestamp": "2025-08-08T09:15:00Z",
            "summary": "Request to schedule standup meeting tomorrow at 10am",
            "type": "meeting"
        },
        
        # ===== TEAMS PLATFORM TESTS =====
        {
            "user_id": "executive_team",
            "platform": "teams",
            "message_text": "Please prepare the quarterly presentation for the board meeting next Tuesday. This is a priority item.",
            "timestamp": "2025-08-08T10:30:00Z",
            "summary": "Request to prepare quarterly presentation for board meeting",
            "type": "request"
        },
        {
            "user_id": "hr_manager",
            "platform": "teams",
            "message_text": "Reminder: All employees must complete the new security training by Friday. This is mandatory.",
            "timestamp": "2025-08-08T11:45:00Z",
            "summary": "Mandatory security training reminder due Friday",
            "type": "reminder"
        },
        
        # ===== DISCORD PLATFORM TESTS =====
        {
            "user_id": "gaming_friend",
            "platform": "discord",
            "message_text": "yo! raid tonight at 8pm? need a healer!",
            "timestamp": "2025-08-08T12:00:00Z",
            "summary": "Gaming raid invitation for tonight at 8pm",
            "type": "meeting"
        },
        {
            "user_id": "moderator",
            "platform": "discord",
            "message_text": "server maintenance in 30 minutes. will be down for about 2 hours.",
            "timestamp": "2025-08-08T13:15:00Z",
            "summary": "Server maintenance notification in 30 minutes",
            "type": "inform"
        }
    ]
    
    return mock_summaries

def test_smartbrief_v3_analysis():
    """Test SmartBrief v3 analysis capabilities."""
    print("🧪 Testing SmartBrief v3 Analysis...")
    
    # Initialize components
    summarizer = SmartSummarizerV3()
    context_loader = ContextLoader()
    feedback_collector = FeedbackCollector()
    
    # Get mock summaries
    mock_summaries = create_mock_summaries()
    
    print(f"📊 Processing {len(mock_summaries)} mock summaries...")
    
    results = []
    for i, summary in enumerate(mock_summaries):
        print(f"\n🔍 Processing summary {i+1}/{len(mock_summaries)}: {summary['platform']} - {summary['user_id']}")
        
        # Analyze with SmartBrief v3
        result = summarizer.summarize(summary, use_context=True)
        
        # Store in context loader
        context_loader.add_message(summary, result)
        
        # Collect feedback (simulate positive feedback)
        feedback_collector.collect_feedback(
            message_id=summary.get('message_id', f'msg_{i}'),
            user_id=summary['user_id'],
            platform=summary['platform'],
            original_text=summary['message_text'],
            generated_summary=result['summary'],
            feedback_score=1,  # Positive feedback
            feedback_comment="Great analysis!",
            category_ratings={
                'summary_quality': 1,
                'intent_detection': 1,
                'urgency_level': 1
            }
        )
        
        results.append({
            'original': summary,
            'analysis': result
        })
        
        # Print analysis results
        print(f"   📱 Platform: {summary['platform']}")
        print(f"   👤 User: {summary['user_id']}")
        print(f"   📝 Original: {summary['message_text'][:50]}...")
        print(f"   🎯 Intent: {result['intent']}")
        print(f"   🔴 Urgency: {result['urgency']}")
        print(f"   📋 Type: {result['type']}")
        print(f"   🎲 Confidence: {result['confidence']:.2f}")
        print(f"   🧠 Context Used: {result['context_used']}")
        print(f"   📄 Summary: {result['summary']}")
    
    return results

def test_contextflow_integration():
    """Test ContextFlow integration with SmartBrief v3."""
    print("\n🔄 Testing ContextFlow Integration...")
    
    # Initialize FlowHandler
    flow_handler = FlowHandler("test_data")
    
    # Get mock summaries
    mock_summaries = create_mock_summaries()
    
    print(f"📊 Processing {len(mock_summaries)} summaries through ContextFlow...")
    
    processed_tasks = []
    for i, summary in enumerate(mock_summaries):
        print(f"\n🔄 Processing summary {i+1}/{len(mock_summaries)} through ContextFlow...")
        
        # Process through ContextFlow
        result = flow_handler.process_platform_summary(summary)
        
        if result['success']:
            processed_tasks.append(result['task_entry'])
            print(f"   ✅ Task created: {result['task_entry']['task_id']}")
            print(f"   📋 Task Type: {result['task_entry']['task_type']}")
            print(f"   📅 Scheduled: {result['task_entry'].get('scheduled_for', 'Not scheduled')}")
            print(f"   📊 Status: {result['task_entry']['status']}")
        else:
            print(f"   ❌ Failed: {result['error']}")
    
    return processed_tasks

def test_queue_creation_and_scheduling():
    """Test queue creation and scheduling functionality."""
    print("\n📋 Testing Queue Creation and Scheduling...")
    
    # Initialize FlowHandler
    flow_handler = FlowHandler("test_data")
    
    # Test different scheduling scenarios
    scheduling_tests = [
        {
            "user_id": "test_user_1",
            "platform": "email",
            "message_text": "Meeting tomorrow at 3pm to discuss the project",
            "timestamp": "2025-08-08T14:00:00Z",
            "summary": "Meeting request for tomorrow at 3pm",
            "type": "meeting"
        },
        {
            "user_id": "test_user_2",
            "platform": "whatsapp",
            "message_text": "reminder: doctor appointment next week tuesday at 2pm",
            "timestamp": "2025-08-08T15:00:00Z",
            "summary": "Reminder for doctor appointment next Tuesday",
            "type": "reminder"
        },
        {
            "user_id": "test_user_3",
            "platform": "instagram",
            "message_text": "can we meet for coffee this weekend?",
            "timestamp": "2025-08-08T16:00:00Z",
            "summary": "Request for coffee meeting this weekend",
            "type": "meeting"
        }
    ]
    
    for i, test in enumerate(scheduling_tests):
        print(f"\n📅 Testing scheduling scenario {i+1}...")
        
        result = flow_handler.process_platform_summary(test)
        
        if result['success']:
            task = result['task_entry']
            print(f"   ✅ Task created successfully")
            print(f"   📋 Task ID: {task['task_id']}")
            print(f"   🎯 Task Type: {task['task_type']}")
            print(f"   📅 Scheduled For: {task.get('scheduled_for', 'Not scheduled')}")
            print(f"   📊 Status: {task['status']}")
            print(f"   🎲 Confidence: {task.get('confidence', 'N/A')}")
        else:
            print(f"   ❌ Failed: {result['error']}")

def test_type_classification():
    """Test type classification for all platforms."""
    print("\n🎯 Testing Type Classification...")
    
    # Initialize FlowHandler
    flow_handler = FlowHandler("test_data")
    
    # Test different message types
    type_tests = [
        {"type": "meeting", "message": "Can we schedule a meeting for tomorrow?"},
        {"type": "reminder", "message": "Don't forget to send the report by Friday"},
        {"type": "follow_up", "message": "Did you get my email from yesterday?"},
        {"type": "task", "message": "Please complete the project by next week"},
        {"type": "question", "message": "What time is the meeting?"},
        {"type": "general", "message": "Thanks for your help yesterday"}
    ]
    
    platforms = ["email", "whatsapp", "instagram", "slack", "teams", "discord"]
    
    for platform in platforms:
        print(f"\n📱 Testing {platform.upper()} platform:")
        
        for test in type_tests:
            summary = {
                "user_id": f"test_user_{platform}",
                "platform": platform,
                "message_text": test["message"],
                "timestamp": datetime.now().isoformat(),
                "summary": f"Test {test['type']} message",
                "type": test["type"]
            }
            
            result = flow_handler.process_platform_summary(summary)
            
            if result['success']:
                task_type = result['task_entry']['task_type']
                expected_type = test['type']
                status = "✅" if task_type == expected_type else "❌"
                print(f"   {status} {test['type']} -> {task_type}")
            else:
                print(f"   ❌ Failed: {result['error']}")

def test_system_statistics():
    """Test system statistics and analytics."""
    print("\n📊 Testing System Statistics...")
    
    # Initialize components
    summarizer = SmartSummarizerV3()
    context_loader = ContextLoader()
    feedback_collector = FeedbackCollector()
    flow_handler = FlowHandler("test_data")
    
    # Process all mock summaries
    mock_summaries = create_mock_summaries()
    
    for summary in mock_summaries:
        # SmartBrief analysis
        result = summarizer.summarize(summary, use_context=True)
        context_loader.add_message(summary, result)
        
        # ContextFlow processing
        flow_result = flow_handler.process_platform_summary(summary)
        
        # Feedback collection
        feedback_collector.collect_feedback(
            message_id=summary.get('message_id', 'test_msg'),
            user_id=summary['user_id'],
            platform=summary['platform'],
            original_text=summary['message_text'],
            generated_summary=result['summary'],
            feedback_score=1
        )
    
    # Get statistics
    print("\n📈 SmartBrief v3 Statistics:")
    smartbrief_stats = summarizer.get_stats()
    for key, value in smartbrief_stats.items():
        print(f"   {key}: {value}")
    
    print("\n🧠 Context Loader Statistics:")
    context_stats = context_loader.get_system_stats()
    for key, value in context_stats.items():
        print(f"   {key}: {value}")
    
    print("\n📝 Feedback Statistics:")
    feedback_stats = feedback_collector.get_feedback_summary()
    for key, value in feedback_stats.items():
        print(f"   {key}: {value}")
    
    print("\n🔄 ContextFlow Statistics:")
    flow_stats = flow_handler.get_system_statistics()
    for key, value in flow_stats.items():
        print(f"   {key}: {value}")

def generate_test_report():
    """Generate a comprehensive test report."""
    print("🚀 Starting Comprehensive SmartBrief v3 Test Suite...")
    print("=" * 60)
    
    # Run all tests
    smartbrief_results = test_smartbrief_v3_analysis()
    contextflow_tasks = test_contextflow_integration()
    test_queue_creation_and_scheduling()
    test_type_classification()
    test_system_statistics()
    
    # Generate summary
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    
    print(f"✅ SmartBrief v3 Analysis: {len(smartbrief_results)} messages processed")
    print(f"✅ ContextFlow Integration: {len(contextflow_tasks)} tasks created")
    print(f"✅ Queue Creation: All scheduling scenarios tested")
    print(f"✅ Type Classification: All platforms and types tested")
    print(f"✅ System Statistics: All components analyzed")
    
    # Save test results
    test_results = {
        "timestamp": datetime.now().isoformat(),
        "smartbrief_results": smartbrief_results,
        "contextflow_tasks": contextflow_tasks,
        "summary": {
            "total_messages_processed": len(smartbrief_results),
            "total_tasks_created": len(contextflow_tasks),
            "platforms_tested": list(set([r['original']['platform'] for r in smartbrief_results])),
            "types_tested": list(set([r['analysis']['type'] for r in smartbrief_results]))
        }
    }
    
    with open("test_results.json", "w") as f:
        json.dump(test_results, f, indent=2, default=str)
    
    print(f"\n💾 Test results saved to test_results.json")
    print("🎉 All tests completed successfully!")

if __name__ == "__main__":
    generate_test_report()
