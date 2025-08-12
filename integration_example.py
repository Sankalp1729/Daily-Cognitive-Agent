#!/usr/bin/env python3
"""
Integration Example: ContextFlow Integrator with Existing Cognitive Agent
Demonstrates how the new platform-smart system integrates with the existing email-based cognitive agent.
"""

import json
import logging
from datetime import datetime
from flow_handler import FlowHandler
from cognitive_agent import CognitiveAgent

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ContextFlowIntegrator:
    """
    Integration class that combines the existing cognitive agent with the new ContextFlow system.
    This demonstrates how the platform-smart capabilities enhance the existing email-focused system.
    """
    
    def __init__(self):
        # Initialize both systems
        self.flow_handler = FlowHandler("integrated_data")
        self.cognitive_agent = CognitiveAgent()
        
        logger.info("ContextFlow Integrator initialized with both systems")
    
    def process_platform_input(self, platform_data):
        """
        Process input from any platform and route to appropriate system.
        
        Args:
            platform_data: Dict containing platform-specific data
        """
        platform = platform_data.get('platform', 'unknown')
        
        if platform == 'email':
            # Route to existing cognitive agent for email processing
            return self._process_email_with_cognitive_agent(platform_data)
        else:
            # Route to new ContextFlow system for other platforms
            return self._process_with_contextflow(platform_data)
    
    def _process_email_with_cognitive_agent(self, email_data):
        """Process email using the existing cognitive agent"""
        logger.info("Processing email with existing cognitive agent")
        
        # Convert to email format expected by cognitive agent
        email_for_agent = {
            'sender': email_data.get('sender', 'unknown@example.com'),
            'subject': email_data.get('subject', 'No Subject'),
            'body': email_data.get('message_text', ''),
            'timestamp': email_data.get('timestamp', datetime.now().isoformat())
        }
        
        # Get prediction from cognitive agent
        prediction = self.cognitive_agent.predict_action(email_for_agent)
        
        # Also process with ContextFlow for unified task management
        contextflow_result = self.flow_handler.process_platform_summary(email_data)
        
        return {
            'platform': 'email',
            'cognitive_agent_prediction': prediction,
            'contextflow_task': contextflow_result,
            'integrated': True
        }
    
    def _process_with_contextflow(self, platform_data):
        """Process non-email platforms with ContextFlow system"""
        logger.info(f"Processing {platform_data.get('platform')} with ContextFlow")
        
        # Process with ContextFlow system
        result = self.flow_handler.process_platform_summary(platform_data)
        
        return {
            'platform': platform_data.get('platform'),
            'contextflow_task': result,
            'integrated': True
        }
    
    def get_unified_dashboard_data(self):
        """Get unified dashboard data from both systems"""
        # Get ContextFlow statistics
        contextflow_stats = self.flow_handler.get_system_statistics()
        
        # Get cognitive agent statistics
        cognitive_stats = self.cognitive_agent.get_statistics()
        
        return {
            'contextflow': {
                'total_users': contextflow_stats['total_users'],
                'total_tasks': contextflow_stats['total_tasks'],
                'platform_distribution': contextflow_stats['platform_distribution'],
                'status_distribution': contextflow_stats['status_distribution']
            },
            'cognitive_agent': {
                'total_feedback': cognitive_stats['total_feedback'],
                'approval_rate': cognitive_stats['approval_rate'],
                'avg_confidence': cognitive_stats['avg_confidence'],
                'top_actions': cognitive_stats['top_actions']
            },
            'integration': {
                'total_platforms': len(contextflow_stats['platform_distribution']),
                'active_systems': ['contextflow', 'cognitive_agent']
            }
        }

def demonstrate_integration():
    """Demonstrate the integration capabilities"""
    logger.info("🚀 Starting ContextFlow Integration Demonstration")
    
    integrator = ContextFlowIntegrator()
    
    # Test data from different platforms
    test_inputs = [
        # Email (processed by both systems)
        {
            "user_id": "user123",
            "platform": "email",
            "sender": "colleague@company.com",
            "subject": "Project Update Required",
            "message_text": "Hi, can you please provide an update on the project status? It's urgent and due by Friday.",
            "timestamp": "2025-08-05T10:00:00Z",
            "summary": "Request for urgent project status update due Friday.",
            "type": "reminder"
        },
        # WhatsApp (processed by ContextFlow only)
        {
            "user_id": "user123",
            "platform": "whatsapp",
            "message_text": "Let's meet tomorrow at 3 pm to discuss the new features",
            "timestamp": "2025-08-05T14:30:00Z",
            "summary": "Meeting request for tomorrow at 3 pm to discuss new features.",
            "type": "meeting"
        },
        # Instagram (processed by ContextFlow only)
        {
            "user_id": "user456",
            "platform": "instagram",
            "message_text": "Great work on the presentation! When can we schedule the follow-up?",
            "timestamp": "2025-08-05T16:45:00Z",
            "summary": "Positive feedback and request for follow-up scheduling.",
            "type": "follow_up"
        }
    ]
    
    # Process each input
    for i, input_data in enumerate(test_inputs, 1):
        logger.info(f"\n--- Processing Input {i} ({input_data['platform']}) ---")
        
        result = integrator.process_platform_input(input_data)
        
        if result['integrated']:
            if input_data['platform'] == 'email':
                logger.info("📧 Email processed with both systems:")
                logger.info(f"   Cognitive Agent Action: {result['cognitive_agent_prediction']['action']}")
                logger.info(f"   Cognitive Agent Confidence: {result['cognitive_agent_prediction']['confidence']}")
                logger.info(f"   ContextFlow Task: {result['contextflow_task']['task_entry']['task_summary']}")
            else:
                logger.info(f"📱 {input_data['platform'].title()} processed with ContextFlow:")
                logger.info(f"   Task: {result['contextflow_task']['task_entry']['task_summary']}")
                logger.info(f"   Type: {result['contextflow_task']['task_entry']['task_type']}")
                logger.info(f"   Scheduled: {result['contextflow_task']['task_entry']['scheduled_for']}")
    
    # Get unified dashboard data
    logger.info(f"\n--- Unified Dashboard Data ---")
    dashboard_data = integrator.get_unified_dashboard_data()
    
    logger.info("ContextFlow Statistics:")
    logger.info(f"   Total Users: {dashboard_data['contextflow']['total_users']}")
    logger.info(f"   Total Tasks: {dashboard_data['contextflow']['total_tasks']}")
    logger.info(f"   Platforms: {dashboard_data['contextflow']['platform_distribution']}")
    
    logger.info("Cognitive Agent Statistics:")
    logger.info(f"   Total Feedback: {dashboard_data['cognitive_agent']['total_feedback']}")
    logger.info(f"   Approval Rate: {dashboard_data['cognitive_agent']['approval_rate']}")
    logger.info(f"   Average Confidence: {dashboard_data['cognitive_agent']['avg_confidence']}")
    
    logger.info("Integration Summary:")
    logger.info(f"   Total Platforms: {dashboard_data['integration']['total_platforms']}")
    logger.info(f"   Active Systems: {dashboard_data['integration']['active_systems']}")
    
    logger.info(f"\n🎉 Integration Demonstration Completed!")

def show_task_queue_example():
    """Show example of the unified task queue"""
    logger.info(f"\n--- Unified Task Queue Example ---")
    
    integrator = ContextFlowIntegrator()
    
    # Get tasks for a user
    user_tasks = integrator.flow_handler.get_user_tasks("user123")
    
    if user_tasks:
        logger.info(f"Tasks for user123:")
        for task in user_tasks:
            logger.info(f"  📋 {task['task_type'].upper()}: {task['task_summary']}")
            logger.info(f"     Platform: {task['platform']}")
            logger.info(f"     Status: {task['status']}")
            logger.info(f"     Scheduled: {task['scheduled_for'] or 'Not scheduled'}")
            logger.info(f"     Priority: {task['priority']}")
            logger.info("")
    else:
        logger.info("No tasks found for user123")

if __name__ == "__main__":
    demonstrate_integration()
    show_task_queue_example()
