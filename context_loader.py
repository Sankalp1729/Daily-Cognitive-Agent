"""
Context Loader - Manages conversation context and message history
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)

class ContextLoader:
    """Manages conversation context and message history for SmartBrief v3."""
    
    def __init__(self, max_context_messages: int = 5):
        self.max_context_messages = max_context_messages
        self.conversation_history = defaultdict(list)  # user_id -> conversation history
        self.context_patterns = defaultdict(list)  # user_id -> context patterns
        self.user_preferences = defaultdict(dict)  # user_id -> preferences
        
    def add_message(self, message_data: Dict[str, Any], analysis_result: Dict[str, Any]):
        """Add a message and its analysis to the conversation history."""
        user_id = message_data['user_id']
        
        # Create context entry
        context_entry = {
            'timestamp': message_data.get('timestamp', datetime.now().isoformat()),
            'platform': message_data['platform'],
            'message_text': message_data['message_text'],
            'analysis': analysis_result,
            'message_id': message_data.get('message_id', f'msg_{datetime.now().timestamp()}')
        }
        
        # Add to conversation history
        self.conversation_history[user_id].append(context_entry)
        
        # Keep only recent messages
        if len(self.conversation_history[user_id]) > self.max_context_messages:
            self.conversation_history[user_id] = self.conversation_history[user_id][-self.max_context_messages:]
        
        # Update context patterns
        self._update_context_patterns(user_id, context_entry)
        
        # Update user preferences
        self._update_user_preferences(user_id, context_entry)
        
        logger.info(f"Added message to context for user {user_id}")
    
    def get_context(self, user_id: str, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get conversation context for a user."""
        context = self.conversation_history.get(user_id, [])
        
        if limit:
            context = context[-limit:]
        
        return context
    
    def get_context_patterns(self, user_id: str) -> List[Dict[str, Any]]:
        """Get context patterns for a user."""
        return self.context_patterns.get(user_id, [])
    
    def get_user_preferences(self, user_id: str) -> Dict[str, Any]:
        """Get user preferences based on conversation history."""
        return self.user_preferences.get(user_id, {})
    
    def _update_context_patterns(self, user_id: str, context_entry: Dict[str, Any]):
        """Update context patterns based on new message."""
        analysis = context_entry['analysis']
        
        pattern = {
            'platform': context_entry['platform'],
            'intent': analysis['intent'],
            'urgency': analysis['urgency'],
            'type': analysis['type'],
            'timestamp': context_entry['timestamp']
        }
        
        self.context_patterns[user_id].append(pattern)
        
        # Keep only recent patterns
        if len(self.context_patterns[user_id]) > self.max_context_messages:
            self.context_patterns[user_id] = self.context_patterns[user_id][-self.max_context_messages:]
    
    def _update_user_preferences(self, user_id: str, context_entry: Dict[str, Any]):
        """Update user preferences based on conversation patterns."""
        analysis = context_entry['analysis']
        
        if user_id not in self.user_preferences:
            self.user_preferences[user_id] = {
                'preferred_platforms': defaultdict(int),
                'common_intents': defaultdict(int),
                'urgency_patterns': defaultdict(int),
                'message_types': defaultdict(int),
                'activity_times': [],
                'last_activity': None
            }
        
        prefs = self.user_preferences[user_id]
        
        # Update platform preferences
        prefs['preferred_platforms'][context_entry['platform']] += 1
        
        # Update intent preferences
        prefs['common_intents'][analysis['intent']] += 1
        
        # Update urgency patterns
        prefs['urgency_patterns'][analysis['urgency']] += 1
        
        # Update message types
        prefs['message_types'][analysis['type']] += 1
        
        # Update activity time
        try:
            timestamp = datetime.fromisoformat(context_entry['timestamp'].replace('Z', '+00:00'))
            prefs['activity_times'].append(timestamp.hour)
            prefs['last_activity'] = context_entry['timestamp']
        except:
            pass
        
        # Keep only recent activity times
        if len(prefs['activity_times']) > 20:
            prefs['activity_times'] = prefs['activity_times'][-20:]
    
    def get_user_insights(self, user_id: str) -> Dict[str, Any]:
        """Get insights about a user's communication patterns."""
        prefs = self.get_user_preferences(user_id)
        context = self.get_context(user_id)
        
        if not prefs or not context:
            return {
                'user_id': user_id,
                'message_count': 0,
                'insights': 'No data available'
            }
        
        # Calculate insights
        total_messages = len(context)
        
        # Most preferred platform
        preferred_platform = max(prefs['preferred_platforms'].items(), key=lambda x: x[1])[0] if prefs['preferred_platforms'] else 'Unknown'
        
        # Most common intent
        common_intent = max(prefs['common_intents'].items(), key=lambda x: x[1])[0] if prefs['common_intents'] else 'Unknown'
        
        # Urgency pattern
        urgency_pattern = max(prefs['urgency_patterns'].items(), key=lambda x: x[1])[0] if prefs['urgency_patterns'] else 'Unknown'
        
        # Preferred message type
        preferred_type = max(prefs['message_types'].items(), key=lambda x: x[1])[0] if prefs['message_types'] else 'Unknown'
        
        # Activity time analysis
        activity_times = prefs.get('activity_times', [])
        if activity_times:
            avg_hour = sum(activity_times) / len(activity_times)
            if avg_hour < 12:
                activity_period = "Morning"
            elif avg_hour < 17:
                activity_period = "Afternoon"
            else:
                activity_period = "Evening"
        else:
            activity_period = "Unknown"
        
        return {
            'user_id': user_id,
            'message_count': total_messages,
            'preferred_platform': preferred_platform,
            'common_intent': common_intent,
            'urgency_pattern': urgency_pattern,
            'preferred_type': preferred_type,
            'activity_period': activity_period,
            'last_activity': prefs.get('last_activity'),
            'insights': f"User primarily uses {preferred_platform} for {common_intent} messages, typically {urgency_pattern} urgency, during {activity_period} hours."
        }
    
    def clear_user_context(self, user_id: str):
        """Clear all context data for a user."""
        if user_id in self.conversation_history:
            del self.conversation_history[user_id]
        if user_id in self.context_patterns:
            del self.context_patterns[user_id]
        if user_id in self.user_preferences:
            del self.user_preferences[user_id]
        
        logger.info(f"Cleared context for user {user_id}")
    
    def export_context(self) -> Dict[str, Any]:
        """Export all context data."""
        return {
            'conversation_history': dict(self.conversation_history),
            'context_patterns': dict(self.context_patterns),
            'user_preferences': dict(self.user_preferences),
            'export_timestamp': datetime.now().isoformat()
        }
    
    def import_context(self, context_data: Dict[str, Any]):
        """Import context data."""
        if 'conversation_history' in context_data:
            self.conversation_history = defaultdict(list, context_data['conversation_history'])
        if 'context_patterns' in context_data:
            self.context_patterns = defaultdict(list, context_data['context_patterns'])
        if 'user_preferences' in context_data:
            self.user_preferences = defaultdict(dict, context_data['user_preferences'])
        
        logger.info("Imported context data")
    
    def get_all_users(self) -> List[str]:
        """Get list of all users with context data."""
        return list(self.conversation_history.keys())
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system-wide statistics."""
        total_users = len(self.conversation_history)
        total_messages = sum(len(history) for history in self.conversation_history.values())
        
        # Platform distribution
        platform_counts = defaultdict(int)
        for history in self.conversation_history.values():
            for entry in history:
                platform_counts[entry['platform']] += 1
        
        # Intent distribution
        intent_counts = defaultdict(int)
        for history in self.conversation_history.values():
            for entry in history:
                intent_counts[entry['analysis']['intent']] += 1
        
        return {
            'total_users': total_users,
            'total_messages': total_messages,
            'avg_messages_per_user': total_messages / total_users if total_users > 0 else 0,
            'platform_distribution': dict(platform_counts),
            'intent_distribution': dict(intent_counts)
        }
