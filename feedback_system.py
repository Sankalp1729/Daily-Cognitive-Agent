"""
Feedback System - Collects and analyzes user feedback on summarization quality
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import defaultdict, Counter
import statistics

logger = logging.getLogger(__name__)

class FeedbackCollector:
    """Collects and analyzes user feedback on SmartBrief v3 summarization quality."""
    
    def __init__(self):
        self.feedback_data = []  # List of feedback entries
        self.feedback_stats = {
            'total_feedback': 0,
            'positive_feedback': 0,
            'negative_feedback': 0,
            'neutral_feedback': 0,
            'satisfaction_rate': 0.0
        }
        
    def collect_feedback(self, message_id: str, user_id: str, platform: str, 
                        original_text: str, generated_summary: str, 
                        feedback_score: int, feedback_comment: str = "",
                        category_ratings: Optional[Dict[str, int]] = None) -> bool:
        """Collect feedback for a specific message summarization."""
        try:
            feedback_entry = {
                'message_id': message_id,
                'user_id': user_id,
                'platform': platform,
                'original_text': original_text,
                'generated_summary': generated_summary,
                'feedback_score': feedback_score,  # 1 (good), 0 (neutral), -1 (poor)
                'feedback_comment': feedback_comment,
                'category_ratings': category_ratings or {},
                'timestamp': datetime.now().isoformat(),
                'feedback_id': f"feedback_{datetime.now().timestamp()}"
            }
            
            self.feedback_data.append(feedback_entry)
            
            # Update statistics
            self._update_feedback_stats()
            
            logger.info(f"Collected feedback for message {message_id} from user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error collecting feedback: {e}")
            return False
    
    def _update_feedback_stats(self):
        """Update feedback statistics."""
        total = len(self.feedback_data)
        
        if total == 0:
            return
        
        positive = sum(1 for f in self.feedback_data if f['feedback_score'] > 0)
        negative = sum(1 for f in self.feedback_data if f['feedback_score'] < 0)
        neutral = sum(1 for f in self.feedback_data if f['feedback_score'] == 0)
        
        self.feedback_stats.update({
            'total_feedback': total,
            'positive_feedback': positive,
            'negative_feedback': negative,
            'neutral_feedback': neutral,
            'satisfaction_rate': positive / total if total > 0 else 0.0
        })
    
    def get_feedback_analytics(self) -> Dict[str, Any]:
        """Get comprehensive feedback analytics."""
        if not self.feedback_data:
            return {
                'overall_metrics': self.feedback_stats,
                'platform_performance': {},
                'category_performance': {},
                'recent_feedback': [],
                'improvement_suggestions': []
            }
        
        # Platform performance analysis
        platform_performance = self._analyze_platform_performance()
        
        # Category performance analysis
        category_performance = self._analyze_category_performance()
        
        # Recent feedback
        recent_feedback = self.feedback_data[-10:]  # Last 10 feedback entries
        
        # Improvement suggestions
        improvement_suggestions = self._generate_improvement_suggestions()
        
        return {
            'overall_metrics': self.feedback_stats,
            'platform_performance': platform_performance,
            'category_performance': category_performance,
            'recent_feedback': recent_feedback,
            'improvement_suggestions': improvement_suggestions
        }
    
    def _analyze_platform_performance(self) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by platform."""
        platform_data = defaultdict(list)
        
        for feedback in self.feedback_data:
            platform_data[feedback['platform']].append(feedback['feedback_score'])
        
        platform_performance = {}
        
        for platform, scores in platform_data.items():
            if scores:
                positive_count = sum(1 for score in scores if score > 0)
                total_count = len(scores)
                satisfaction_rate = positive_count / total_count if total_count > 0 else 0.0
                avg_score = statistics.mean(scores) if scores else 0.0
                
                platform_performance[platform] = {
                    'total_feedback': total_count,
                    'positive_feedback': positive_count,
                    'satisfaction_rate': satisfaction_rate,
                    'average_score': avg_score
                }
        
        return platform_performance
    
    def _analyze_category_performance(self) -> Dict[str, Dict[str, Any]]:
        """Analyze performance by category ratings."""
        category_data = defaultdict(list)
        
        for feedback in self.feedback_data:
            if feedback.get('category_ratings'):
                for category, rating in feedback['category_ratings'].items():
                    category_data[category].append(rating)
        
        category_performance = {}
        
        for category, ratings in category_data.items():
            if ratings:
                avg_rating = statistics.mean(ratings)
                positive_count = sum(1 for rating in ratings if rating > 0)
                total_count = len(ratings)
                satisfaction_rate = positive_count / total_count if total_count > 0 else 0.0
                
                category_performance[category] = {
                    'total_ratings': total_count,
                    'positive_ratings': positive_count,
                    'satisfaction_rate': satisfaction_rate,
                    'average': avg_rating
                }
        
        return category_performance
    
    def _generate_improvement_suggestions(self) -> List[str]:
        """Generate improvement suggestions based on feedback analysis."""
        suggestions = []
        
        if not self.feedback_data:
            return suggestions
        
        # Analyze negative feedback patterns
        negative_feedback = [f for f in self.feedback_data if f['feedback_score'] < 0]
        
        if negative_feedback:
            # Platform-specific issues
            platform_issues = defaultdict(int)
            for feedback in negative_feedback:
                platform_issues[feedback['platform']] += 1
            
            worst_platform = max(platform_issues.items(), key=lambda x: x[1])[0] if platform_issues else None
            if worst_platform:
                suggestions.append(f"Focus on improving {worst_platform} summarization quality - {platform_issues[worst_platform]} negative feedback")
            
            # Category-specific issues
            category_issues = defaultdict(list)
            for feedback in negative_feedback:
                if feedback.get('category_ratings'):
                    for category, rating in feedback['category_ratings'].items():
                        if rating < 0:
                            category_issues[category].append(rating)
            
            for category, ratings in category_issues.items():
                if len(ratings) >= 2:  # At least 2 negative ratings
                    suggestions.append(f"Improve {category} detection and processing")
            
            # Common themes in negative feedback
            negative_comments = [f['feedback_comment'] for f in negative_feedback if f['feedback_comment']]
            if negative_comments:
                suggestions.append("Review negative feedback comments for common themes")
        
        # Overall satisfaction rate
        if self.feedback_stats['satisfaction_rate'] < 0.7:
            suggestions.append("Overall satisfaction rate below 70% - consider system-wide improvements")
        
        # Recent trend analysis
        recent_feedback = self.feedback_data[-20:]  # Last 20 feedback entries
        if len(recent_feedback) >= 10:
            recent_scores = [f['feedback_score'] for f in recent_feedback]
            recent_avg = statistics.mean(recent_scores)
            overall_avg = statistics.mean([f['feedback_score'] for f in self.feedback_data])
            
            if recent_avg < overall_avg:
                suggestions.append("Recent performance declining - investigate recent changes")
            elif recent_avg > overall_avg:
                suggestions.append("Recent performance improving - continue current approach")
        
        return suggestions
    
    def get_feedback_by_user(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all feedback from a specific user."""
        return [f for f in self.feedback_data if f['user_id'] == user_id]
    
    def get_feedback_by_platform(self, platform: str) -> List[Dict[str, Any]]:
        """Get all feedback for a specific platform."""
        return [f for f in self.feedback_data if f['platform'] == platform]
    
    def get_feedback_by_score(self, score: int) -> List[Dict[str, Any]]:
        """Get all feedback with a specific score."""
        return [f for f in self.feedback_data if f['feedback_score'] == score]
    
    def get_recent_feedback(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get feedback from the last N hours."""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_feedback = []
        for feedback in self.feedback_data:
            try:
                feedback_time = datetime.fromisoformat(feedback['timestamp'].replace('Z', '+00:00'))
                if feedback_time >= cutoff_time:
                    recent_feedback.append(feedback)
            except:
                continue
        
        return recent_feedback
    
    def get_feedback_trends(self, days: int = 7) -> Dict[str, Any]:
        """Get feedback trends over the last N days."""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        daily_feedback = defaultdict(list)
        
        for feedback in self.feedback_data:
            try:
                feedback_time = datetime.fromisoformat(feedback['timestamp'].replace('Z', '+00:00'))
                if feedback_time >= cutoff_date:
                    date_key = feedback_time.strftime('%Y-%m-%d')
                    daily_feedback[date_key].append(feedback['feedback_score'])
            except:
                continue
        
        trends = {}
        for date, scores in daily_feedback.items():
            if scores:
                trends[date] = {
                    'total_feedback': len(scores),
                    'average_score': statistics.mean(scores),
                    'satisfaction_rate': sum(1 for s in scores if s > 0) / len(scores)
                }
        
        return trends
    
    def export_feedback(self) -> str:
        """Export feedback data as JSON string."""
        export_data = {
            'feedback_data': self.feedback_data,
            'feedback_stats': self.feedback_stats,
            'export_timestamp': datetime.now().isoformat()
        }
        
        return json.dumps(export_data, indent=2, default=str)
    
    def import_feedback(self, feedback_json: str) -> bool:
        """Import feedback data from JSON string."""
        try:
            import_data = json.loads(feedback_json)
            
            if 'feedback_data' in import_data:
                self.feedback_data = import_data['feedback_data']
            
            if 'feedback_stats' in import_data:
                self.feedback_stats.update(import_data['feedback_stats'])
            
            logger.info("Imported feedback data successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error importing feedback data: {e}")
            return False
    
    def clear_feedback(self, user_id: Optional[str] = None):
        """Clear feedback data for a specific user or all users."""
        if user_id:
            self.feedback_data = [f for f in self.feedback_data if f['user_id'] != user_id]
            logger.info(f"Cleared feedback for user {user_id}")
        else:
            self.feedback_data = []
            self.feedback_stats = {
                'total_feedback': 0,
                'positive_feedback': 0,
                'negative_feedback': 0,
                'neutral_feedback': 0,
                'satisfaction_rate': 0.0
            }
            logger.info("Cleared all feedback data")
    
    def get_feedback_summary(self) -> Dict[str, Any]:
        """Get a summary of feedback data."""
        if not self.feedback_data:
            return {
                'total_feedback': 0,
                'message': 'No feedback data available'
            }
        
        # Basic stats
        total = len(self.feedback_data)
        positive = sum(1 for f in self.feedback_data if f['feedback_score'] > 0)
        negative = sum(1 for f in self.feedback_data if f['feedback_score'] < 0)
        neutral = sum(1 for f in self.feedback_data if f['feedback_score'] == 0)
        
        # Platform distribution
        platform_distribution = Counter(f['platform'] for f in self.feedback_data)
        
        # User distribution
        user_distribution = Counter(f['user_id'] for f in self.feedback_data)
        
        # Recent activity
        recent_feedback = self.get_recent_feedback(hours=24)
        
        return {
            'total_feedback': total,
            'positive_feedback': positive,
            'negative_feedback': negative,
            'neutral_feedback': neutral,
            'satisfaction_rate': positive / total if total > 0 else 0.0,
            'platform_distribution': dict(platform_distribution),
            'user_distribution': dict(user_distribution),
            'recent_activity': len(recent_feedback),
            'message': f"Collected {total} feedback entries with {positive/total*100:.1f}% satisfaction rate"
        }
