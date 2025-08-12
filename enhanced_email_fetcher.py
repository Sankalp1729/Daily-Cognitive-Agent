#!/usr/bin/env python3
"""
Enhanced Email Fetcher with Environment Configuration
Integrates with the cognitive agent system for automatic processing
"""

import imaplib
import email
from email.header import decode_header
import os
import json
from datetime import datetime, timedelta
import re
from typing import List, Dict, Any, Optional
import base64
import logging
from pathlib import Path
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedEmailFetcher:
    """Enhanced email fetcher with environment configuration and cognitive agent integration"""
    
    def __init__(self, config_file: str = "env_configuration.env"):
        """
        Initialize enhanced email fetcher
        
        Args:
            config_file: Path to environment configuration file
        """
        self.config = self._load_config(config_file)
        self.email_address = self.config.get('EMAIL_USERNAME')
        self.password = self.config.get('EMAIL_PASSWORD')
        self.imap_server = self.config.get('IMAP_SERVER', 'imap.gmail.com')
        self.imap_port = int(self.config.get('IMAP_PORT', 993))
        self.use_ssl = self.config.get('IMAP_USE_SSL', 'true').lower() == 'true'
        
        # Email processing settings
        fetch_interval_str = self.config.get('EMAIL_FETCH_INTERVAL', '300')
        max_fetch_str = self.config.get('EMAIL_MAX_FETCH', '50')
        
        # Clean up the values (remove comments)
        fetch_interval_str = fetch_interval_str.split('#')[0].strip()
        max_fetch_str = max_fetch_str.split('#')[0].strip()
        
        self.fetch_interval = int(fetch_interval_str)
        self.max_fetch = int(max_fetch_str)
        self.label_filter = self.config.get('EMAIL_LABEL_FILTER', 'INBOX')
        self.summary_enabled = self.config.get('EMAIL_SUMMARY_ENABLED', 'true').lower() == 'true'
        self.auto_classify = self.config.get('EMAIL_AUTO_CLASSIFY', 'true').lower() == 'true'
        
        # Filtering settings
        self.priority_keywords = self.config.get('EMAIL_PRIORITY_KEYWORDS', '').split(',')
        self.filter_sender = self.config.get('EMAIL_FILTER_SENDER', '')
        self.filter_subject = self.config.get('EMAIL_FILTER_SUBJECT', '').split(',')
        self.exclude_sender = self.config.get('EMAIL_EXCLUDE_SENDER', '').split(',')
        
        # Summary settings
        summary_length_str = self.config.get('EMAIL_SUMMARY_LENGTH', '150')
        summary_length_str = summary_length_str.split('#')[0].strip()
        self.summary_length = int(summary_length_str)
        self.include_attachments = self.config.get('EMAIL_INCLUDE_ATTACHMENTS', 'true').lower() == 'true'
        self.attachment_types = self.config.get('EMAIL_ATTACHMENT_TYPES', '').split(',')
        
        # Data storage
        self.data_dir = Path("integrated_data")
        self.data_dir.mkdir(exist_ok=True)
        self.processed_emails_file = self.data_dir / "processed_emails.json"
        self._load_processed_emails()
        
        logger.info(f"EnhancedEmailFetcher initialized for {self.email_address}")
    
    def _load_config(self, config_file: str) -> Dict[str, str]:
        """Load configuration from environment file"""
        config = {}
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        config[key.strip()] = value.strip()
        
        # Also load from environment variables
        for key in config.keys():
            env_value = os.getenv(key)
            if env_value:
                config[key] = env_value
        
        return config
    
    def _load_processed_emails(self):
        """Load list of already processed emails"""
        if self.processed_emails_file.exists():
            try:
                with open(self.processed_emails_file, 'r') as f:
                    self.processed_emails = json.load(f)
            except Exception as e:
                logger.error(f"Error loading processed emails: {e}")
                self.processed_emails = []
        else:
            self.processed_emails = []
    
    def _save_processed_emails(self):
        """Save list of processed emails"""
        try:
            with open(self.processed_emails_file, 'w') as f:
                json.dump(self.processed_emails, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving processed emails: {e}")
    
    def connect(self) -> bool:
        """Connect to email server"""
        try:
            if self.use_ssl:
                self.mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            else:
                self.mail = imaplib.IMAP4(self.imap_server, self.imap_port)
            
            self.mail.login(self.email_address, self.password)
            logger.info(f"Connected to {self.imap_server}")
            return True
            
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from email server"""
        if hasattr(self, 'mail'):
            try:
                self.mail.logout()
                logger.info("Disconnected from email server")
            except Exception as e:
                logger.error(f"Error disconnecting: {e}")
    
    def clean_text(self, text: str) -> str:
        """Clean email text content"""
        if not text:
            return ""
        
        # Decode if needed
        if isinstance(text, bytes):
            text = text.decode('utf-8', errors='ignore')
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove common email artifacts
        text = re.sub(r'\[image:.*?\]', '', text)
        text = re.sub(r'\[.*?\]', '', text)
        
        # Clean up URLs
        text = re.sub(r'https?://[^\s]+', lambda m: f"🔗 {m.group(0)}", text)
        
        # Clean up whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text)
        
        return text.strip()
    
    def get_email_body(self, msg) -> str:
        """Extract email body from message"""
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    try:
                        body = part.get_payload(decode=True).decode()
                        break
                    except:
                        continue
        else:
            try:
                body = msg.get_payload(decode=True).decode()
            except:
                body = str(msg.get_payload())
        
        return self.clean_text(body)
    
    def get_attachments(self, msg) -> List[Dict[str, Any]]:
        """Extract attachment information"""
        attachments = []
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_maintype() == 'multipart':
                    continue
                if part.get('Content-Disposition') is None:
                    continue
                
                filename = part.get_filename()
                if filename:
                    # Decode filename if needed
                    if isinstance(filename, bytes):
                        filename = filename.decode()
                    
                    # Check if attachment type is allowed
                    file_ext = filename.split('.')[-1].lower() if '.' in filename else ''
                    if not self.attachment_types or file_ext in self.attachment_types:
                        attachments.append({
                            'filename': filename,
                            'content_type': part.get_content_type(),
                            'size': len(part.get_payload())
                        })
        
        return attachments
    
    def should_process_email(self, email_data: Dict[str, Any]) -> bool:
        """Determine if email should be processed based on filters"""
        # Check if already processed
        email_id = email_data.get('message_id')
        if email_id in self.processed_emails:
            return False
        
        # Check sender filters
        sender = email_data.get('sender', '').lower()
        if self.exclude_sender:
            for exclude in self.exclude_sender:
                if exclude.strip() and exclude.strip().lower() in sender:
                    return False
        
        if self.filter_sender:
            if self.filter_sender.lower() not in sender:
                return False
        
        # Check subject filters
        subject = email_data.get('subject', '').lower()
        if self.filter_subject:
            has_keyword = False
            for keyword in self.filter_subject:
                if keyword.strip() and keyword.strip().lower() in subject:
                    has_keyword = True
                    break
            if not has_keyword:
                return False
        
        return True
    
    def classify_email_priority(self, email_data: Dict[str, Any]) -> str:
        """Classify email priority based on content"""
        text = f"{email_data.get('subject', '')} {email_data.get('body', '')}".lower()
        
        # Check for priority keywords
        for keyword in self.priority_keywords:
            if keyword.strip() and keyword.strip().lower() in text:
                return 'high'
        
        # Check for urgency indicators
        urgency_indicators = ['urgent', 'asap', 'immediately', 'deadline', 'critical']
        for indicator in urgency_indicators:
            if indicator in text:
                return 'high'
        
        return 'medium'
    
    def fetch_emails(self, max_emails: Optional[int] = None) -> List[Dict[str, Any]]:
        """Fetch emails from server"""
        if not hasattr(self, 'mail'):
            if not self.connect():
                return []
        
        max_emails = max_emails or self.max_fetch
        emails = []
        
        try:
            # Select mailbox
            self.mail.select(self.label_filter)
            
            # Search for recent emails
            _, message_numbers = self.mail.search(None, 'ALL')
            email_list = message_numbers[0].split()
            
            # Get the most recent emails
            recent_emails = email_list[-max_emails:] if len(email_list) > max_emails else email_list
            
            for num in recent_emails:
                try:
                    _, msg_data = self.mail.fetch(num, '(RFC822)')
                    email_body = msg_data[0][1]
                    msg = email.message_from_bytes(email_body)
                    
                    # Extract email data
                    subject = decode_header(msg["subject"])[0][0]
                    if isinstance(subject, bytes):
                        subject = subject.decode()
                    
                    sender = decode_header(msg["from"])[0][0]
                    if isinstance(sender, bytes):
                        sender = sender.decode()
                    
                    date = msg["date"]
                    message_id = msg["message-id"]
                    
                    body = self.get_email_body(msg)
                    attachments = self.get_attachments(msg) if self.include_attachments else []
                    
                    email_data = {
                        'message_id': message_id,
                        'subject': subject or '',
                        'sender': sender or '',
                        'date': date,
                        'body': body,
                        'attachments': attachments,
                        'priority': self.classify_email_priority({
                            'subject': subject,
                            'body': body
                        })
                    }
                    
                    if self.should_process_email(email_data):
                        emails.append(email_data)
                    
                except Exception as e:
                    logger.error(f"Error processing email {num}: {e}")
                    continue
            
            logger.info(f"Fetched {len(emails)} new emails")
            return emails
            
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []
    
    def create_summary_for_cognitive_agent(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create summary format compatible with cognitive agent"""
        # Create a concise summary
        subject = email_data.get('subject', '')
        body = email_data.get('body', '')
        
        # Truncate body for summary
        if len(body) > self.summary_length:
            body = body[:self.summary_length] + "..."
        
        summary_text = f"Email from {email_data.get('sender', 'Unknown')}: {subject}"
        if body:
            summary_text += f" - {body}"
        
        # Determine task type based on content
        content = f"{subject} {body}".lower()
        task_type = 'general'
        
        if any(word in content for word in ['meeting', 'schedule', 'appointment']):
            task_type = 'meeting'
        elif any(word in content for word in ['report', 'submit', 'deadline', 'due']):
            task_type = 'task'
        elif any(word in content for word in ['remind', 'don\'t forget', 'remember']):
            task_type = 'reminder'
        elif any(word in content for word in ['follow up', 'check', 'status']):
            task_type = 'follow_up'
        
        return {
            'user_id': 'email_user',  # Default user ID for emails
            'platform': 'email',
            'message_text': f"Subject: {subject}\n\n{body}",
            'timestamp': datetime.now().isoformat(),
            'summary': summary_text,
            'type': task_type,
            'priority': email_data.get('priority', 'medium'),
            'sender': email_data.get('sender', ''),
            'attachments': email_data.get('attachments', [])
        }
    
    def process_emails_for_cognitive_agent(self) -> List[Dict[str, Any]]:
        """Process emails and convert to cognitive agent format"""
        emails = self.fetch_emails()
        summaries = []
        
        for email_data in emails:
            try:
                summary = self.create_summary_for_cognitive_agent(email_data)
                summaries.append(summary)
                
                # Mark as processed
                self.processed_emails.append(email_data.get('message_id'))
                
            except Exception as e:
                logger.error(f"Error creating summary for email: {e}")
        
        # Save processed emails list
        self._save_processed_emails()
        
        logger.info(f"Created {len(summaries)} summaries for cognitive agent")
        return summaries
    
    def run_continuous_fetch(self, callback=None):
        """Run continuous email fetching"""
        logger.info(f"Starting continuous email fetch (interval: {self.fetch_interval}s)")
        
        while True:
            try:
                summaries = self.process_emails_for_cognitive_agent()
                
                if summaries and callback:
                    for summary in summaries:
                        callback(summary)
                
                time.sleep(self.fetch_interval)
                
            except KeyboardInterrupt:
                logger.info("Stopping continuous email fetch")
                break
            except Exception as e:
                logger.error(f"Error in continuous fetch: {e}")
                time.sleep(60)  # Wait before retrying
        
        self.disconnect()

def main():
    """Test the enhanced email fetcher"""
    fetcher = EnhancedEmailFetcher()
    
    # Test single fetch
    print("Testing email fetch...")
    summaries = fetcher.process_emails_for_cognitive_agent()
    
    print(f"Found {len(summaries)} email summaries:")
    for i, summary in enumerate(summaries, 1):
        print(f"\n{i}. {summary['summary'][:100]}...")
        print(f"   Type: {summary['type']}")
        print(f"   Priority: {summary['priority']}")

if __name__ == "__main__":
    main()
