"""
SmartBrief v3 - Context-Aware Message Summarizer
Advanced summarization system with platform-specific optimization and context awareness.
"""

import json
import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import defaultdict, Counter
import random

logger = logging.getLogger(__name__)

class SmartSummarizerV3:
    """Advanced context-aware message summarizer with platform optimization."""
    
    def __init__(self, max_context_messages: int = 3):
        self.max_context_messages = max_context_messages
        self.context_memory = defaultdict(list)  # user_id -> recent messages
        self.stats = {
            'processed': 0,
            'context_usage_rate': 0.0,
            'unique_users': 0,
            'platforms': Counter(),
            'intents': Counter(),
            'total_context_entries': 0
        }
        
        # Platform-specific patterns and optimizations
        self.platform_patterns = {
            'whatsapp': {
                'casual_keywords': ['yo', 'hey', 'whats up', 'cool', 'awesome', 'thanks'],
                'emoji_patterns': [r'[😀-🙏🌀-🗿]', r'[🀄-🃏]', r'[🈀-🈯]'],
                'urgency_indicators': ['asap', 'urgent', 'quick', 'now', 'today'],
                'formality_level': 'casual'
            },
            'email': {
                'formal_keywords': ['please', 'kindly', 'regards', 'sincerely', 'best regards'],
                'business_patterns': [r'\b(meeting|report|deadline|project|client)\b'],
                'urgency_indicators': ['urgent', 'asap', 'deadline', 'important', 'critical'],
                'formality_level': 'formal'
            },
            'slack': {
                'work_keywords': ['team', 'project', 'update', 'status', 'meeting'],
                'urgency_patterns': [r'\b(urgent|asap|now|today|blocking)\b'],
                'formality_level': 'semi-formal'
            },
            'teams': {
                'professional_keywords': ['meeting', 'presentation', 'review', 'approval'],
                'urgency_indicators': ['urgent', 'asap', 'deadline', 'important'],
                'formality_level': 'professional'
            },
            'instagram': {
                'social_keywords': ['love', 'amazing', 'beautiful', 'awesome', 'cool'],
                'emoji_patterns': [r'[😀-🙏🌀-🗿]', r'[🀄-🃏]', r'[🈀-🈯]'],
                'formality_level': 'very_casual'
            },
            'discord': {
                'gaming_keywords': ['game', 'server', 'channel', 'role', 'mod'],
                'casual_patterns': [r'\b(yo|hey|whats up|cool|awesome)\b'],
                'formality_level': 'casual'
            }
        }
        
        # Intent detection patterns
        self.intent_patterns = {
            'question': [
                r'\b(what|when|where|who|why|how)\b',
                r'\?',
                r'\b(can you|could you|would you)\b',
                r'\b(is|are|do|does|did)\b'
            ],
            'request': [
                r'\b(please|can you|could you|would you mind)\b',
                r'\b(need|want|require|looking for)\b',
                r'\b(send|share|provide|give)\b'
            ],
            'inform': [
                r'\b(fyi|for your information|just letting you know)\b',
                r'\b(update|status|progress)\b',
                r'\b(completed|finished|done)\b'
            ],
            'meeting': [
                r'\b(meeting|call|conference|standup|sync)\b',
                r'\b(schedule|arrange|set up)\b',
                r'\b(tomorrow|today|next week)\b'
            ],
            'reminder': [
                r'\b(remind|don\'t forget|remember)\b',
                r'\b(due|deadline|important)\b',
                r'\b(asap|urgent|quick)\b'
            ],
            'follow_up': [
                r'\b(follow up|check in|status)\b',
                r'\b(did you|have you|any updates)\b',
                r'\b(still waiting|no response)\b'
            ]
        }
        
        # Urgency detection patterns
        self.urgency_patterns = {
            'high': [
                r'\b(urgent|asap|emergency|critical|immediate)\b',
                r'\b(now|today|tonight|right away)\b',
                r'\b(blocking|stopped|broken|down)\b',
                r'!{2,}',  # Multiple exclamation marks
                r'\b(deadline|due date)\b'
            ],
            'medium': [
                r'\b(soon|shortly|quick|fast)\b',
                r'\b(tomorrow|next week|this week)\b',
                r'\b(important|priority)\b',
                r'!',  # Single exclamation mark
            ],
            'low': [
                r'\b(whenever|no rush|take your time)\b',
                r'\b(later|sometime|eventually)\b',
                r'\b(optional|if possible)\b'
            ]
        }
    
    def _detect_platform_style(self, message_text: str, platform: str) -> Dict[str, Any]:
        """Detect platform-specific style and characteristics."""
        text_lower = message_text.lower()
        platform_config = self.platform_patterns.get(platform, {})
        
        # Count emojis
        emoji_count = 0
        for pattern in platform_config.get('emoji_patterns', []):
            emoji_count += len(re.findall(pattern, message_text))
        
        # Detect formality level
        formality_level = platform_config.get('formality_level', 'neutral')
        
        # Count platform-specific keywords
        keyword_matches = 0
        for keyword_list in ['casual_keywords', 'formal_keywords', 'work_keywords', 'professional_keywords', 'social_keywords', 'gaming_keywords']:
            keywords = platform_config.get(keyword_list, [])
            for keyword in keywords:
                if keyword in text_lower:
                    keyword_matches += 1
        
        return {
            'emoji_count': emoji_count,
            'formality_level': formality_level,
            'keyword_matches': keyword_matches,
            'platform_optimized': keyword_matches > 0 or emoji_count > 0
        }
    
    def _detect_intent(self, message_text: str) -> str:
        """Detect the primary intent of the message."""
        text_lower = message_text.lower()
        intent_scores = defaultdict(int)
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                intent_scores[intent] += len(matches)
        
        if intent_scores:
            return max(intent_scores, key=intent_scores.get)
        return 'inform'  # Default intent
    
    def _detect_urgency(self, message_text: str) -> str:
        """Detect the urgency level of the message."""
        text_lower = message_text.lower()
        urgency_scores = defaultdict(int)
        
        for urgency, patterns in self.urgency_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text_lower, re.IGNORECASE)
                urgency_scores[urgency] += len(matches)
        
        if urgency_scores:
            return max(urgency_scores, key=urgency_scores.get)
        return 'low'  # Default urgency
    
    def _detect_message_type(self, message_text: str, intent: str) -> str:
        """Detect the message type based on content and intent."""
        text_lower = message_text.lower()
        
        # Type-specific patterns
        type_patterns = {
            'meeting': [r'\b(meeting|call|conference|standup|sync)\b'],
            'reminder': [r'\b(remind|don\'t forget|remember|due|deadline)\b'],
            'follow_up': [r'\b(follow up|check in|status|update|progress)\b'],
            'task': [r'\b(do|complete|finish|work on|create|make)\b'],
            'question': [r'\?', r'\b(what|when|where|who|why|how)\b'],
            'general': []
        }
        
        for msg_type, patterns in type_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    return msg_type
        
        # Fallback based on intent
        intent_to_type = {
            'question': 'question',
            'request': 'task',
            'meeting': 'meeting',
            'reminder': 'reminder',
            'follow_up': 'follow_up',
            'inform': 'general'
        }
        
        return intent_to_type.get(intent, 'general')
    
    def _generate_summary(self, message_text: str, platform: str, intent: str, 
                         urgency: str, platform_style: Dict[str, Any]) -> str:
        """Generate a platform-optimized summary."""
        # Platform-specific summary templates
        summary_templates = {
            'whatsapp': {
                'question': "Question about {topic}",
                'request': "Request for {topic}",
                'meeting': "Meeting request for {topic}",
                'reminder': "Reminder about {topic}",
                'follow_up': "Follow-up on {topic}",
                'inform': "Info about {topic}"
            },
            'email': {
                'question': "Inquiry regarding {topic}",
                'request': "Request for {topic}",
                'meeting': "Meeting scheduling for {topic}",
                'reminder': "Reminder for {topic}",
                'follow_up': "Follow-up request for {topic}",
                'inform': "Information update on {topic}"
            },
            'slack': {
                'question': "Question about {topic}",
                'request': "Request for {topic}",
                'meeting': "Meeting request for {topic}",
                'reminder': "Reminder about {topic}",
                'follow_up': "Status update request for {topic}",
                'inform': "Update on {topic}"
            },
            'teams': {
                'question': "Inquiry about {topic}",
                'request': "Request for {topic}",
                'meeting': "Meeting scheduling for {topic}",
                'reminder': "Reminder for {topic}",
                'follow_up': "Follow-up on {topic}",
                'inform': "Information about {topic}"
            },
            'instagram': {
                'question': "Question about {topic}",
                'request': "Request for {topic}",
                'meeting': "Meeting request for {topic}",
                'reminder': "Reminder about {topic}",
                'follow_up': "Follow-up on {topic}",
                'inform': "Info about {topic}"
            },
            'discord': {
                'question': "Question about {topic}",
                'request': "Request for {topic}",
                'meeting': "Meeting request for {topic}",
                'reminder': "Reminder about {topic}",
                'follow_up': "Follow-up on {topic}",
                'inform': "Info about {topic}"
            }
        }
        
        # Extract key topic from message
        topic = self._extract_topic(message_text)
        
        # Get template for platform and intent
        templates = summary_templates.get(platform, summary_templates['email'])
        template = templates.get(intent, templates['inform'])
        
        # Generate summary
        summary = template.format(topic=topic)
        
        # Add urgency indicator if high
        if urgency == 'high':
            summary += " (URGENT)"
        elif urgency == 'medium':
            summary += " (Important)"
        
        return summary
    
    def _extract_topic(self, message_text: str) -> str:
        """Extract the main topic from the message."""
        # Simple topic extraction - can be enhanced with NLP
        words = message_text.lower().split()
        
        # Remove common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
        
        # Find most relevant words
        relevant_words = [word for word in words if word not in stop_words and len(word) > 3]
        
        if relevant_words:
            # Return first few relevant words as topic
            topic_words = relevant_words[:3]
            return ' '.join(topic_words).title()
        
        return "General Message"
    
    def _get_context(self, user_id: str) -> List[Dict[str, Any]]:
        """Get recent context for a user."""
        return self.context_memory.get(user_id, [])[-self.max_context_messages:]
    
    def _update_context(self, message_data: Dict[str, Any], result: Dict[str, Any]):
        """Update context memory for a user."""
        user_id = message_data['user_id']
        
        context_entry = {
            'message': message_data['message_text'],
            'platform': message_data['platform'],
            'timestamp': message_data['timestamp'],
            'intent': result['intent'],
            'urgency': result['urgency'],
            'type': result['type']
        }
        
        self.context_memory[user_id].append(context_entry)
        
        # Keep only recent messages
        if len(self.context_memory[user_id]) > self.max_context_messages:
            self.context_memory[user_id] = self.context_memory[user_id][-self.max_context_messages:]
    
    def _use_context_for_analysis(self, message_text: str, context: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Use context to improve analysis."""
        if not context:
            return {'context_used': False, 'reasoning': []}
        
        reasoning = []
        context_used = False
        
        # Check for follow-up patterns
        last_message = context[-1] if context else None
        if last_message:
            # Check if this is a follow-up
            follow_up_indicators = ['did you', 'have you', 'any updates', 'still waiting', 'no response']
            if any(indicator in message_text.lower() for indicator in follow_up_indicators):
                reasoning.append("Detected follow-up pattern based on context")
                context_used = True
            
            # Check for urgency escalation
            if last_message['urgency'] == 'low' and 'urgent' in message_text.lower():
                reasoning.append("Detected urgency escalation from previous message")
                context_used = True
            
            # Check for meeting scheduling
            if 'meeting' in last_message['message'].lower() and 'time' in message_text.lower():
                reasoning.append("Detected meeting scheduling follow-up")
                context_used = True
        
        return {
            'context_used': context_used,
            'reasoning': reasoning
        }
    
    def summarize(self, message_data: Dict[str, Any], use_context: bool = True) -> Dict[str, Any]:
        """Summarize a single message with context awareness."""
        message_text = message_data['message_text']
        platform = message_data['platform']
        user_id = message_data['user_id']
        
        # Get context if enabled
        context = self._get_context(user_id) if use_context else []
        context_analysis = self._use_context_for_analysis(message_text, context)
        
        # Detect platform style
        platform_style = self._detect_platform_style(message_text, platform)
        
        # Detect intent
        intent = self._detect_intent(message_text)
        
        # Detect urgency
        urgency = self._detect_urgency(message_text)
        
        # Detect message type
        message_type = self._detect_message_type(message_text, intent)
        
        # Generate summary
        summary = self._generate_summary(message_text, platform, intent, urgency, platform_style)
        
        # Calculate confidence based on pattern matches
        confidence = min(0.95, 0.3 + (platform_style['keyword_matches'] * 0.1) + 
                        (len(context_analysis['reasoning']) * 0.1) + 
                        (platform_style['emoji_count'] * 0.05))
        
        # Create result
        result = {
            'summary': summary,
            'intent': intent,
            'urgency': urgency,
            'type': message_type,
            'confidence': confidence,
            'context_used': context_analysis['context_used'],
            'platform_optimized': platform_style['platform_optimized'],
            'reasoning': context_analysis['reasoning'] + [
                f"Detected {intent} intent",
                f"Assessed {urgency} urgency level",
                f"Identified {message_type} message type",
                f"Platform style: {platform_style['formality_level']}"
            ]
        }
        
        # Update context
        self._update_context(message_data, result)
        
        # Update statistics
        self._update_stats(message_data, result)
        
        return result
    
    def batch_summarize(self, messages: List[Dict[str, Any]], use_context: bool = True) -> List[Dict[str, Any]]:
        """Summarize multiple messages in batch."""
        results = []
        
        for message in messages:
            result = self.summarize(message, use_context=use_context)
            results.append(result)
        
        return results
    
    def _update_stats(self, message_data: Dict[str, Any], result: Dict[str, Any]):
        """Update internal statistics."""
        self.stats['processed'] += 1
        self.stats['platforms'][message_data['platform']] += 1
        self.stats['intents'][result['intent']] += 1
        self.stats['total_context_entries'] = sum(len(context) for context in self.context_memory.values())
        
        # Calculate context usage rate
        if self.stats['processed'] > 0:
            context_used_count = sum(1 for _ in range(self.stats['processed']) if result.get('context_used', False))
            self.stats['context_usage_rate'] = context_used_count / self.stats['processed']
        
        # Update unique users
        self.stats['unique_users'] = len(self.context_memory)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current statistics."""
        return self.stats.copy()
    
    def clear_context(self, user_id: Optional[str] = None):
        """Clear context memory for a user or all users."""
        if user_id:
            if user_id in self.context_memory:
                del self.context_memory[user_id]
        else:
            self.context_memory.clear()
    
    def export_context(self) -> Dict[str, Any]:
        """Export context memory for persistence."""
        return {
            'context_memory': dict(self.context_memory),
            'stats': self.stats,
            'export_timestamp': datetime.now().isoformat()
        }
    
    def import_context(self, context_data: Dict[str, Any]):
        """Import context memory from exported data."""
        if 'context_memory' in context_data:
            self.context_memory = defaultdict(list, context_data['context_memory'])
        if 'stats' in context_data:
            self.stats.update(context_data['stats'])

def summarize_message(message_data: Dict[str, Any], use_context: bool = True) -> Dict[str, Any]:
    """Convenience function for single message summarization."""
    summarizer = SmartSummarizerV3()
    return summarizer.summarize(message_data, use_context=use_context)
