import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import time
import random

from cognitive_agent import CognitiveAgent
from email_simulator import EmailSimulator
from steganography import SteganographyModule
from email_fetcher import RealEmailFetcher
from flow_handler import FlowHandler
from smart_summarizer_v3 import SmartSummarizerV3, summarize_message
from context_loader import ContextLoader
from feedback_system import FeedbackCollector

# Page configuration
st.set_page_config(
    page_title="Daily Cognitive Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'agent' not in st.session_state:
    st.session_state.agent = CognitiveAgent()

if 'email_simulator' not in st.session_state:
    st.session_state.email_simulator = EmailSimulator()

if 'steganography' not in st.session_state:
    st.session_state.steganography = SteganographyModule()

if 'current_email' not in st.session_state:
    st.session_state.current_email = None

if 'stealth_logs' not in st.session_state:
    st.session_state.stealth_logs = []

if 'feedback_history' not in st.session_state:
    st.session_state.feedback_history = []

if 'email_fetcher' not in st.session_state:
    st.session_state.email_fetcher = None

if 'use_real_emails' not in st.session_state:
    st.session_state.use_real_emails = False

if 'fetched_emails' not in st.session_state:
    st.session_state.fetched_emails = []

if 'flow_handler' not in st.session_state:
    st.session_state.flow_handler = FlowHandler("dashboard_data")

if 'contextflow_tasks' not in st.session_state:
    st.session_state.contextflow_tasks = []

if 'smart_summarizer' not in st.session_state:
    st.session_state.smart_summarizer = SmartSummarizerV3()

if 'context_loader' not in st.session_state:
    st.session_state.context_loader = ContextLoader()

if 'feedback_collector' not in st.session_state:
    st.session_state.feedback_collector = FeedbackCollector()

if 'processed_messages' not in st.session_state:
    st.session_state.processed_messages = []

if 'feedback_submitted' not in st.session_state:
    st.session_state.feedback_submitted = {}

if 'current_message' not in st.session_state:
    st.session_state.current_message = None

if 'current_analysis' not in st.session_state:
    st.session_state.current_analysis = None

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main-header {
        font-family: 'Poppins', sans-serif;
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    .inbox-header {
        font-family: 'Poppins', sans-serif;
        font-size: 2.2rem;
        font-weight: 600;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 1.5rem;
        position: relative;
    }
    
    .inbox-header::after {
        content: '';
        position: absolute;
        bottom: -10px;
        left: 50%;
        transform: translateX(-50%);
        width: 80px;
        height: 4px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 2px;
    }
    
    .prediction-header {
        font-family: 'Poppins', sans-serif;
        font-size: 2.2rem;
        font-weight: 600;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 1.5rem;
        position: relative;
    }
    
    .prediction-header::after {
        content: '';
        position: absolute;
        bottom: -10px;
        left: 50%;
        transform: translateX(-50%);
        width: 80px;
        height: 4px;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 2px;
    }
    
    .prediction-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        color: white;
        font-family: 'Inter', sans-serif;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .prediction-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.4);
    }
    
    .prediction-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.5rem;
        font-weight: 600;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    
    .action-prediction {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        padding: 1rem 2rem;
        border-radius: 25px;
        font-size: 1.3rem;
        font-weight: 600;
        font-family: 'Poppins', sans-serif;
        box-shadow: 0 6px 20px rgba(79, 172, 254, 0.4);
        display: inline-block;
        margin: 1rem 0;
        text-align: center;
        width: 100%;
    }
    
    .confidence-container {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 15px;
        padding: 1rem;
        margin: 1rem 0;
        text-align: center;
    }
    
    .confidence-label {
        font-family: 'Poppins', sans-serif;
        font-size: 1.1rem;
        font-weight: 600;
        color: white;
        margin-bottom: 0.5rem;
    }
    
    .explanation-card {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        color: #2c3e50;
        font-family: 'Inter', sans-serif;
        font-style: italic;
        font-size: 1.1rem;
        line-height: 1.6;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
    }
    
    .feedback-button-container {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 1rem;
        margin-top: 2rem;
    }
    
    .approve-button {
        background: linear-gradient(135deg, #00d4aa 0%, #01a085 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 1rem;
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        font-size: 1.1rem;
        cursor: pointer;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        box-shadow: 0 6px 20px rgba(0, 212, 170, 0.3);
    }
    
    .approve-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(0, 212, 170, 0.4);
    }
    
    .reject-button {
        background: linear-gradient(135deg, #ef5350 0%, #d32f2f 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 1rem;
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        font-size: 1.1rem;
        cursor: pointer;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        box-shadow: 0 6px 20px rgba(239, 83, 80, 0.3);
    }
    
    .reject-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(239, 83, 80, 0.4);
    }
    
    .correction-button {
        background: linear-gradient(135deg, #ffa726 0%, #ff9800 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 1rem;
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        font-size: 1.1rem;
        cursor: pointer;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        box-shadow: 0 6px 20px rgba(255, 167, 38, 0.3);
    }
    
    .correction-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(255, 167, 38, 0.4);
    }
    
    .email-metadata {
        background: linear-gradient(135deg, #e8f5e8 0%, #f1f8e9 100%);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 5px solid #4caf50;
        font-family: 'Inter', sans-serif;
    }
    
    .email-metadata strong {
        color: #2e7d32;
        font-weight: 600;
    }
    
    .priority-high {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        border-left: 5px solid #f44336;
        color: #c62828;
    }
    
    .priority-medium {
        background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%);
        border-left: 5px solid #ff9800;
        color: #ef6c00;
    }
    
    .priority-low {
        background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%);
        border-left: 5px solid #4caf50;
        color: #2e7d32;
    }
    
    .real-email-badge {
        background: linear-gradient(135deg, #00d4aa 0%, #01a085 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        font-family: 'Poppins', sans-serif;
        display: inline-block;
        margin-left: 1rem;
        box-shadow: 0 4px 15px rgba(0, 212, 170, 0.3);
    }
    
    .no-email-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 3rem;
        text-align: center;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        color: white;
        font-family: 'Inter', sans-serif;
        margin: 2rem 0;
    }
    
    .no-email-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        opacity: 0.8;
    }
    
    .no-email-text {
        font-size: 1.3rem;
        font-weight: 500;
        font-family: 'Poppins', sans-serif;
    }
    
    .dashboard-header {
        font-family: 'Poppins', sans-serif;
        font-size: 2.5rem;
        font-weight: 600;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        color: white;
        font-family: 'Inter', sans-serif;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.4);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        font-size: 1rem;
        font-weight: 500;
        opacity: 0.9;
    }
    
    .chart-container {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 10px 30px rgba(240, 147, 251, 0.3);
        margin: 1rem 0;
    }
    
    .performance-card {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 10px 30px rgba(79, 172, 254, 0.3);
        margin: 1rem 0;
    }
    
    .section-header {
        font-family: 'Poppins', sans-serif;
        font-size: 1.8rem;
        font-weight: 600;
        color: #2c3e50;
        margin: 2rem 0 1rem 0;
        text-align: center;
        position: relative;
    }
    
    .section-header::after {
        content: '';
        position: absolute;
        bottom: -10px;
        left: 50%;
        transform: translateX(-50%);
        width: 60px;
        height: 4px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 2px;
    }
    
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 1.5rem;
        margin: 2rem 0;
    }
    
    .email-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border: 2px solid #e3f2fd;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .email-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 35px rgba(0,0,0,0.15);
    }
    
    .email-card h4 {
        font-family: 'Poppins', sans-serif;
        color: #2c3e50;
        font-size: 1.4rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .email-card p {
        font-family: 'Inter', sans-serif;
        color: #34495e;
        font-size: 1rem;
        margin: 0.5rem 0;
        line-height: 1.6;
    }
    
    .email-card strong {
        color: #2c3e50;
        font-weight: 600;
    }
    
    .confidence-high {
        color: #00d4aa;
        font-weight: 700;
        font-size: 1.2rem;
        text-shadow: 0 2px 4px rgba(0, 212, 170, 0.3);
    }
    
    .confidence-medium {
        color: #ffa726;
        font-weight: 700;
        font-size: 1.2rem;
        text-shadow: 0 2px 4px rgba(255, 167, 38, 0.3);
    }
    
    .confidence-low {
        color: #ef5350;
        font-weight: 700;
        font-size: 1.2rem;
        text-shadow: 0 2px 4px rgba(239, 83, 80, 0.3);
    }
    
    .action-badge {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.8rem 1.5rem;
        border-radius: 25px;
        font-size: 1.1rem;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        display: inline-block;
        margin: 0.5rem 0;
    }
    
    .feedback-buttons {
        display: flex;
        gap: 1rem;
        margin-top: 1rem;
    }
    
    .sender-info {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        border-left: 5px solid #2196f3;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
        font-family: 'Inter', sans-serif;
    }
    
    .subject-line {
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
        border-left: 5px solid #ff9800;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
    }
    
    .email-body {
        background: linear-gradient(135deg, #fafafa 0%, #f5f5f5 100%);
        border: 2px solid #e0e0e0;
        border-radius: 15px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        font-family: 'Inter', sans-serif;
    }
    
    .no-data-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 20px;
        padding: 3rem;
        text-align: center;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        font-family: 'Inter', sans-serif;
    }
    
    .no-data-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        opacity: 0.6;
    }
    
    .no-data-text {
        font-size: 1.2rem;
        color: #6c757d;
        font-weight: 500;
    }
    
    .chart-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.5rem;
        font-weight: 600;
        color: white;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .performance-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.5rem;
        font-weight: 600;
        color: white;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .metric-icon {
        font-size: 2rem;
        margin-bottom: 1rem;
    }
    
    .trend-indicator {
        font-size: 1.2rem;
        margin-left: 0.5rem;
    }
    
    .trend-up {
        color: #00d4aa;
    }
    
    .trend-down {
        color: #ef5350;
    }
    
    .trend-stable {
        color: #ffa726;
    }
    
    .section-header {
        font-family: 'Poppins', sans-serif;
        font-size: 1.8rem;
        font-weight: 600;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 2rem 0 1rem 0;
    }
    
    .task-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        color: white;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
        transition: transform 0.3s ease;
    }
    
    .task-card:hover {
        transform: translateY(-2px);
    }
    
    .stats-card {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        border-radius: 15px;
        padding: 1.5rem;
        color: white;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 8px 25px rgba(79, 172, 254, 0.3);
    }
    
    .metric-card {
        background-color: #f8f9fa;
        color: #212529;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .intent-high { 
        border-left-color: #dc3545; 
        background-color: #fff5f5;
    }
    .intent-medium { 
        border-left-color: #ffc107; 
        background-color: #fffbf0;
    }
    .intent-low { 
        border-left-color: #28a745; 
        background-color: #f8fff8;
    }
    .platform-whatsapp { 
        background-color: #e8f5e8; 
        color: #155724;
    }
    .platform-email { 
        background-color: #e8e8f5; 
        color: #383d41;
    }
    .platform-slack { 
        background-color: #f5e8f5; 
        color: #721c24;
    }
    .platform-teams { 
        background-color: #e8f4f8; 
        color: #0c5460;
    }
    .platform-instagram { 
        background-color: #ffe8f5; 
        color: #856404;
    }
    .platform-discord { 
        background-color: #f0e8ff; 
        color: #6f42c1;
    }
    .feedback-positive { 
        background-color: #d4edda; 
        border-color: #c3e6cb; 
        color: #155724;
    }
    .feedback-negative { 
        background-color: #f8d7da; 
        border-color: #f5c6cb; 
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">🧠 Daily Cognitive Agent</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🎛️ Agent Controls")
        
        # Real Email Connection
        st.subheader("📧 Email Source")
        use_real_emails = st.checkbox("🔗 Connect to Real Gmail", value=st.session_state.use_real_emails)
        
        if use_real_emails:
            st.session_state.use_real_emails = True
            
            # Gmail App Password input
            app_password = st.text_input("🔑 Gmail App Password", type="password", 
                                       help="Enter your Gmail App Password (not regular password)")
            
            if app_password:
                if st.session_state.email_fetcher is None:
                    st.session_state.email_fetcher = RealEmailFetcher("blackhole01729@gmail.com", app_password)
                
                # Test connection
                if st.button("🔗 Test Connection", use_container_width=True):
                    if st.session_state.email_fetcher.connect():
                        st.success("✅ Connected to Gmail successfully!")
                        st.session_state.email_fetcher.disconnect()
                    else:
                        st.error("❌ Failed to connect. Check your App Password.")
                
                # Fetch real emails
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("📬 Fetch Recent Emails", use_container_width=True):
                        with st.spinner("📥 Fetching recent emails from Gmail..."):
                            emails = st.session_state.email_fetcher.fetch_recent_emails(10)
                            if emails:
                                st.session_state.fetched_emails = emails
                                st.success(f"✅ Fetched {len(emails)} recent emails!")
                                st.rerun()
                            else:
                                st.error("❌ No emails found or connection failed.")
                
                with col2:
                    # Search by sender
                    sender_search = st.text_input("🔍 Search by sender email:", placeholder="e.g., support@company.com")
                    if st.button("🔍 Search Sender", use_container_width=True):
                        if sender_search:
                            with st.spinner(f"📥 Searching emails from {sender_search}..."):
                                emails = st.session_state.email_fetcher.fetch_emails_by_sender(sender_search, 10)
                                if emails:
                                    st.session_state.fetched_emails = emails
                                    st.success(f"✅ Found {len(emails)} emails from {sender_search}!")
                                    st.rerun()
                                else:
                                    st.error(f"❌ No emails found from {sender_search}")
                        else:
                            st.error("❌ Please enter a sender email address")
                
                # Email selection
                if st.session_state.fetched_emails:
                    st.subheader(f"📧 Select Email to Analyze ({len(st.session_state.fetched_emails)} emails available)")
                    
                    # Refresh button
                    if st.button("🔄 Refresh Email List", use_container_width=True):
                        with st.spinner("📥 Refreshing emails..."):
                            emails = st.session_state.email_fetcher.fetch_recent_emails(10)
                            if emails:
                                st.session_state.fetched_emails = emails
                                st.success(f"✅ Refreshed! {len(emails)} emails available.")
                                st.rerun()
                            else:
                                st.error("❌ Failed to refresh emails.")
                    
                    # Create email options for selection
                    email_options = []
                    for i, email in enumerate(st.session_state.fetched_emails):
                        # Truncate subject if too long
                        subject = email['subject'][:50] + "..." if len(email['subject']) > 50 else email['subject']
                        option_text = f"{i+1}. {subject} - {email['sender']}"
                        email_options.append((option_text, i))
                    
                    # Email selection dropdown
                    selected_option = st.selectbox(
                        "Choose an email:",
                        options=[opt[0] for opt in email_options],
                        index=0
                    )
                    
                    # Get selected email index
                    selected_index = next(opt[1] for opt in email_options if opt[0] == selected_option)
                    selected_email = st.session_state.fetched_emails[selected_index]
                    
                    # Show selected email preview
                    st.markdown(f"**Selected:** {selected_email['subject']}")
                    st.markdown(f"**From:** {selected_email['sender']}")
                    st.markdown(f"**Time:** {selected_email['timestamp'][:19]}")
                    
                    # Analyze selected email button
                    if st.button("🔍 Analyze Selected Email", use_container_width=True):
                        st.session_state.current_email = selected_email
                        
                        # Get agent prediction
                        prediction = st.session_state.agent.predict_action(st.session_state.current_email)
                        
                        # Generate stealth log
                        stealth_entry = st.session_state.steganography.generate_stealth_log(
                            st.session_state.current_email,
                            prediction
                        )
                        st.session_state.stealth_logs.append(stealth_entry)
                        
                        st.success("✅ Email analyzed! Check the main area for results.")
                        st.rerun()
                    
                    # Clear fetched emails
                    if st.button("🗑️ Clear Fetched Emails", use_container_width=True):
                        st.session_state.fetched_emails = []
                        st.session_state.current_email = None
                        st.success("✅ Cleared fetched emails!")
                        st.rerun()
        else:
            st.session_state.use_real_emails = False
            st.session_state.email_fetcher = None
        
        st.divider()
        
        # Generate simulated email
        if st.button("🎲 Generate Simulated Email", use_container_width=True):
            # Generate email with higher chance of blackhole01729@gmail.com
            if random.random() < 0.3:  # 30% chance
                email_types = ["urgent", "question", "newsletter"]
                email_type = random.choice(email_types)
                st.session_state.current_email = st.session_state.email_simulator.generate_specific_email(
                    sender="blackhole01729@gmail.com",
                    subject_type=email_type
                )
            else:
                st.session_state.current_email = st.session_state.email_simulator.generate_email()
            
            # Get agent prediction
            prediction = st.session_state.agent.predict_action(st.session_state.current_email)
            
            # Generate stealth log
            stealth_entry = st.session_state.steganography.generate_stealth_log(
                st.session_state.current_email,
                prediction
            )
            st.session_state.stealth_logs.append(stealth_entry)
            
            st.rerun()
        
        # Generate multiple emails
        if st.button("📬 Generate Inbox (10 emails)", use_container_width=True):
            inbox = st.session_state.email_simulator.generate_inbox(10)
            for email in inbox:
                prediction = st.session_state.agent.predict_action(email)
                stealth_entry = st.session_state.steganography.generate_stealth_log(email, prediction)
                st.session_state.stealth_logs.append(stealth_entry)
            st.rerun()
        
        st.divider()
        
        # Agent settings
        st.subheader("🤖 Agent Settings")
        learning_rate = st.slider("Learning Rate", 0.01, 0.5, st.session_state.agent.learning_rate, 0.01)
        epsilon = st.slider("Exploration Rate (Epsilon)", 0.0, 1.0, st.session_state.agent.epsilon, 0.05)
        
        if learning_rate != st.session_state.agent.learning_rate or epsilon != st.session_state.agent.epsilon:
            st.session_state.agent.learning_rate = learning_rate
            st.session_state.agent.epsilon = epsilon
        
        # Statistics
        stats = st.session_state.agent.get_statistics()
        st.subheader("📊 Quick Stats")
        st.metric("Total Feedback", stats['total_feedback'])
        st.metric("Approval Rate", f"{stats['approval_rate']:.1%}")
        st.metric("Avg Confidence", f"{stats['avg_confidence']:.3f}")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="inbox-header">📧 Inbox Simulator</div>', unsafe_allow_html=True)
        
        if st.session_state.current_email:
            display_email_card(st.session_state.current_email)
        else:
            st.markdown("""
            <div class="no-email-card">
                <div class="no-email-icon">📧</div>
                <div class="no-email-text">Click 'Generate New Email' to start!</div>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="prediction-header">🤖 Agent Prediction</div>', unsafe_allow_html=True)
        
        if st.session_state.current_email:
            # Get latest prediction
            prediction = st.session_state.agent.predict_action(st.session_state.current_email)
            display_prediction_card(prediction)
        else:
            st.markdown("""
            <div class="no-email-card">
                <div class="no-email-icon">🤖</div>
                <div class="no-email-text">No email to analyze</div>
            </div>
            """, unsafe_allow_html=True)

def format_email_body(body_text):
    """Format and clean email body text"""
    if not body_text:
        return "No content available"
    
    # Remove HTML-like tags and clean up the text
    import re
    
    # Remove HTML tags
    body_text = re.sub(r'<[^>]+>', '', body_text)
    
    # Remove common email artifacts
    body_text = re.sub(r'\[image:.*?\]', '', body_text)  # Remove image placeholders
    body_text = re.sub(r'\[.*?\]', '', body_text)  # Remove other brackets
    
    # Clean up URLs (make them readable)
    body_text = re.sub(r'https?://[^\s]+', lambda m: f"🔗 {m.group(0)}", body_text)
    
    # Clean up excessive whitespace
    body_text = re.sub(r'\n\s*\n', '\n\n', body_text)  # Remove excessive line breaks
    body_text = re.sub(r' +', ' ', body_text)  # Remove multiple spaces
    
    # Clean up the text
    body_text = body_text.strip()
    
    # Add some formatting for better readability
    lines = body_text.split('\n')
    formatted_lines = []
    
    for line in lines:
        line = line.strip()
        if line:
            # Make important lines stand out
            if any(keyword in line.lower() for keyword in ['urgent', 'important', 'action required', 'security']):
                line = f"⚠️ {line}"
            elif any(keyword in line.lower() for keyword in ['password', 'account', 'login']):
                line = f"🔐 {line}"
            elif any(keyword in line.lower() for keyword in ['http', 'www']):
                line = f"🔗 {line}"
            
            formatted_lines.append(line)
    
    return '\n'.join(formatted_lines)

def display_email_card(email):
    """Display email information in a card format"""
    # Color coding for priority
    priority_colors = {
        'high': '🔴',
        'medium': '🟡', 
        'low': '🟢'
    }
    priority_icon = priority_colors.get(email['priority'], '⚪')
    
    # Check if this is a real email
    is_real_email = email.get('real_email', False)
    
    # Create the email card using Streamlit components
    with st.container():
        st.markdown("---")
        
        # Subject line
        subject_col1, subject_col2 = st.columns([4, 1])
        with subject_col1:
            st.markdown(f"### 📧 {email['subject']}")
        with subject_col2:
            if is_real_email:
                st.success("🔗 REAL EMAIL")
        
        # Email metadata
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**👤 From:** {email['sender']}")
            st.markdown(f"**🕒 Time:** {email['timestamp'][:19]}")
        
        with col2:
            st.markdown(f"**📊 Priority:** {priority_icon} {email['priority'].title()}")
            st.markdown(f"**📎 Attachments:** {len(email['attachments'])}")
        
        # Message ID for real emails
        if is_real_email:
            st.code(f"Message ID: {email.get('message_id', 'N/A')}", language="text")
        
        # Email body
        with st.expander("📄 Email Body", expanded=False):
            formatted_body = format_email_body(email['body'])
            st.text_area("Email Content", value=formatted_body, height=200, disabled=True, label_visibility="collapsed")
        
        st.markdown("---")

def display_prediction_card(prediction):
    """Display agent prediction with confidence and explanation"""
    action = prediction['action']
    confidence = prediction['confidence']
    explanation = prediction['explanation']
    
    # Confidence color and icon
    if confidence > 0.7:
        conf_color = "🟢"
        conf_status = "High"
    elif confidence > 0.4:
        conf_color = "🟡"
        conf_status = "Medium"
    else:
        conf_color = "🔴"
        conf_status = "Low"
    
    # Create prediction card using Streamlit components
    with st.container():
        st.markdown("---")
        st.markdown("### 🎯 Agent Prediction")
        
        # Action badge
        st.markdown(f"**Predicted Action:**")
        st.info(f"**{action}**")
        
        # Confidence level
        st.markdown(f"**Confidence Level:** {conf_color} {conf_status} ({confidence:.3f})")
        
        # AI Explanation
        st.markdown("**🤖 AI Explanation:**")
        st.markdown(f"*{explanation}*")
        
        st.markdown("---")
    
    # Feedback buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("👍 Approve", use_container_width=True, type="primary"):
            handle_feedback('approve')
    
    with col2:
        if st.button("👎 Reject", use_container_width=True):
            handle_feedback('reject')
    
    with col3:
        # Action correction dropdown
        correct_action = st.selectbox(
            "Correct Action:",
            st.session_state.agent.actions,
            index=st.session_state.agent.actions.index(prediction['action'])
        )
        
        if st.button("✅ Submit Correction", use_container_width=True):
            handle_feedback('reject', correct_action)

def handle_feedback(feedback_type, correct_action=None):
    """Handle user feedback and update agent"""
    if st.session_state.current_email:
        # Get current prediction
        prediction = st.session_state.agent.predict_action(st.session_state.current_email)
        
        # Update agent with feedback
        feedback_entry = st.session_state.agent.receive_feedback(
            st.session_state.current_email,
            prediction['action'],
            feedback_type,
            correct_action
        )
        
        # Add to feedback history
        st.session_state.feedback_history.append(feedback_entry)
        
        # Show success message
        if feedback_type == 'approve':
            st.success("✅ Feedback recorded! Agent learning from approval.")
        else:
            st.success("✅ Feedback recorded! Agent learning from correction.")
        
        # Clear current email
        st.session_state.current_email = None
        time.sleep(1)
        st.rerun()

def show_dashboard():
    """Show the feedback dashboard with visualizations"""
    st.markdown('<h1 class="dashboard-header">📊 Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    stats = st.session_state.agent.get_statistics()
    
    if stats['total_feedback'] == 0:
        st.markdown("""
        <div class="no-data-card">
            <div class="no-data-icon">📈</div>
            <div class="no-data-text">No feedback data available yet.<br>Start interacting with emails to see beautiful analytics!</div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Enhanced Metrics Section
    st.markdown('<h2 class="section-header">📊 Key Performance Metrics</h2>', unsafe_allow_html=True)
    
    # Calculate trend indicators
    approval_trend = "📈" if stats['approval_rate'] > 0.7 else "📉" if stats['approval_rate'] < 0.3 else "➡️"
    confidence_trend = "📈" if stats['avg_confidence'] > 0.6 else "📉" if stats['avg_confidence'] < 0.4 else "➡️"
    
    # Metrics Grid with Icons and Colors
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🎯</div>
            <div class="metric-value">{stats['total_feedback']}</div>
            <div class="metric-label">Total Feedback</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">✅</div>
            <div class="metric-value">{stats['approval_rate']:.1%} {approval_trend}</div>
            <div class="metric-label">Approval Rate</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🧠</div>
            <div class="metric-value">{stats['avg_confidence']:.3f} {confidence_trend}</div>
            <div class="metric-label">Avg Confidence</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">⚡</div>
            <div class="metric-value">{st.session_state.agent.learning_rate:.2f}</div>
            <div class="metric-label">Learning Rate</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts Section
    st.markdown('<h2 class="section-header">📈 Data Visualizations</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Action distribution with enhanced styling
        if stats['top_actions']:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown('<div class="chart-title">🎯 Action Distribution</div>', unsafe_allow_html=True)
            
            actions_df = pd.DataFrame(stats['top_actions'], columns=['Action', 'Count'])
            fig = px.bar(
                actions_df, 
                x='Action', 
                y='Count',
                color='Count',
                color_continuous_scale='viridis',
                title=''
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', size=12),
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        # Top senders with enhanced styling
        if stats['top_senders']:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.markdown('<div class="chart-title">👥 Top Senders</div>', unsafe_allow_html=True)
            
            senders_df = pd.DataFrame(stats['top_senders'], columns=['Sender', 'Count'])
            fig = px.pie(
                senders_df, 
                values='Count', 
                names='Sender',
                title='',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', size=12),
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Recent Performance Section
    if stats['recent_performance']:
        st.markdown('<h2 class="section-header">📈 Performance Trends</h2>', unsafe_allow_html=True)
        
        st.markdown('<div class="performance-card">', unsafe_allow_html=True)
        st.markdown('<div class="performance-title">🚀 Recent Performance Analytics</div>', unsafe_allow_html=True)
        
        perf_df = pd.DataFrame(stats['recent_performance'])
        perf_df['timestamp'] = pd.to_datetime(perf_df['timestamp'])
        
        fig = go.Figure()
        
        # Reward line
        fig.add_trace(go.Scatter(
            x=perf_df['timestamp'], 
            y=perf_df['reward'], 
            mode='lines+markers', 
            name='🎯 Reward',
            line=dict(color='#00d4aa', width=3),
            marker=dict(size=8, color='#00d4aa')
        ))
        
        # Confidence line
        fig.add_trace(go.Scatter(
            x=perf_df['timestamp'], 
            y=perf_df['confidence'], 
            mode='lines+markers', 
            name='🧠 Confidence', 
            yaxis='y2',
            line=dict(color='#667eea', width=3),
            marker=dict(size=8, color='#667eea')
        ))
        
        fig.update_layout(
            title='',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white', size=12),
            xaxis=dict(
                title='Time',
                gridcolor='rgba(255,255,255,0.1)',
                titlefont=dict(color='white')
            ),
            yaxis=dict(
                title='Reward',
                gridcolor='rgba(255,255,255,0.1)',
                titlefont=dict(color='white'),
                tickfont=dict(color='white')
            ),
            yaxis2=dict(
                title='Confidence',
                overlaying='y', 
                side='right',
                gridcolor='rgba(255,255,255,0.1)',
                titlefont=dict(color='white'),
                tickfont=dict(color='white')
            ),
            legend=dict(
                font=dict(color='white'),
                bgcolor='rgba(0,0,0,0.3)',
                bordercolor='rgba(255,255,255,0.2)'
            ),
            margin=dict(l=20, r=20, t=40, b=20)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

def show_stealth_logs():
    """Show stealth logs with embedded data"""
    st.markdown('<h1 class="dashboard-header">🕵️ Stealth Intelligence Logs</h1>', unsafe_allow_html=True)
    
    if not st.session_state.stealth_logs:
        st.markdown("""
        <div class="no-data-card">
            <div class="no-data-icon">🕵️</div>
            <div class="no-data-text">No stealth logs available yet.<br>Start analyzing emails to see hidden intelligence data!</div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    st.markdown('<h2 class="section-header">🔍 Recent Stealth Operations</h2>', unsafe_allow_html=True)
    
    # Show recent logs with enhanced styling
    for i, log in enumerate(reversed(st.session_state.stealth_logs[-10:])):  # Show last 10
        with st.expander(f"🔐 {log['subject']} - {log['emoji_trigger']}", expanded=False):
            st.markdown(f"""
            <div class="email-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                    <h4 style="margin: 0;">📧 {log['subject']}</h4>
                    <span class="action-badge">{log['emoji_trigger']}</span>
                </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                <div class="sender-info">
                    <strong>👤 Sender:</strong> {log['sender']}<br>
                    <strong>🎯 Action:</strong> {log['predicted_action']}<br>
                    <strong>🧠 Confidence:</strong> {log['confidence']:.3f}<br>
                    <strong>💭 Explanation:</strong> {log['explanation']}
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                # Decode stealth data
                decoded = st.session_state.steganography.decode_stealth_data(log)
                
                if 'error' not in decoded:
                    st.markdown("""
                    <div style="background: linear-gradient(135deg, #00d4aa 0%, #00b894 100%); 
                                border-radius: 15px; padding: 1rem; color: white; margin-bottom: 1rem;">
                        <strong>✅ Stealth Data Decoded Successfully!</strong>
                    </div>
                    """, unsafe_allow_html=True)
                    st.json(decoded['extracted_data'])
                else:
                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #ef5350 0%, #e53935 100%); 
                                border-radius: 15px; padding: 1rem; color: white; margin-bottom: 1rem;">
                        <strong>❌ Decoding Error:</strong> {decoded['error']}
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            border-radius: 15px; padding: 1rem; color: white;">
                    <strong>🎭 Emoji Trigger:</strong> {log['emoji_trigger']}
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)

def show_feedback_history():
    """Show detailed feedback history"""
    st.markdown('<h1 class="dashboard-header">📝 Learning History</h1>', unsafe_allow_html=True)
    
    if not st.session_state.feedback_history:
        st.markdown("""
        <div class="no-data-card">
            <div class="no-data-icon">📝</div>
            <div class="no-data-text">No feedback history available yet.<br>Start providing feedback to see your learning journey!</div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    st.markdown('<h2 class="section-header">🔍 Feedback Analytics</h2>', unsafe_allow_html=True)
    
    # Convert to DataFrame for better display
    df = pd.DataFrame(st.session_state.feedback_history)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_feedback = len(df)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">📊</div>
            <div class="metric-value">{total_feedback}</div>
            <div class="metric-label">Total Feedback</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        approvals = len(df[df['user_feedback'] == 'approve'])
        approval_rate = (approvals / total_feedback * 100) if total_feedback > 0 else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">✅</div>
            <div class="metric-value">{approval_rate:.1f}%</div>
            <div class="metric-label">Approval Rate</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        unique_senders = df['sender'].nunique()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">👥</div>
            <div class="metric-value">{unique_senders}</div>
            <div class="metric-label">Unique Senders</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        avg_reward = df['reward'].mean() if 'reward' in df.columns else 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🎯</div>
            <div class="metric-value">{avg_reward:.2f}</div>
            <div class="metric-label">Avg Reward</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('<h2 class="section-header">🔍 Filter & Explore</h2>', unsafe_allow_html=True)
    
    # Filter options with enhanced styling
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">🎛️ Filter Options</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        feedback_filter = st.selectbox(
            "Filter by feedback type:", 
            ['All', 'approve', 'reject'],
            help="Choose to filter by approval or rejection feedback"
        )
    
    with col2:
        sender_filter = st.selectbox(
            "Filter by sender:", 
            ['All'] + list(df['sender'].unique()),
            help="Choose to filter by specific email senders"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Apply filters
    filtered_df = df.copy()
    if feedback_filter != 'All':
        filtered_df = filtered_df[filtered_df['user_feedback'] == feedback_filter]
    if sender_filter != 'All':
        filtered_df = filtered_df[filtered_df['sender'] == sender_filter]
    
    # Display filtered data with enhanced styling
    st.markdown('<h2 class="section-header">📋 Detailed Records</h2>', unsafe_allow_html=True)
    
    if len(filtered_df) > 0:
        # Style the dataframe
        st.markdown("""
        <style>
        .dataframe {
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 15px;
            padding: 1rem;
            box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Display with custom styling
        st.dataframe(
            filtered_df,
            use_container_width=True,
            column_config={
                "timestamp": st.column_config.DatetimeColumn("🕒 Timestamp"),
                "sender": st.column_config.TextColumn("👤 Sender"),
                "subject": st.column_config.TextColumn("📧 Subject"),
                "predicted_action": st.column_config.TextColumn("🎯 Predicted Action"),
                "user_feedback": st.column_config.SelectboxColumn("✅ User Feedback", options=['approve', 'reject']),
                "reward": st.column_config.NumberColumn("🎯 Reward", format="%.2f")
            }
        )
        
        # Show summary of filtered data
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    border-radius: 15px; padding: 1rem; color: white; margin-top: 1rem;">
            <strong>📊 Showing {len(filtered_df)} records</strong> 
            {f"for {feedback_filter} feedback" if feedback_filter != 'All' else ''}
            {f"from {sender_filter}" if sender_filter != 'All' else ''}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="no-data-card">
            <div class="no-data-icon">🔍</div>
            <div class="no-data-text">No records match your current filters.<br>Try adjusting your filter criteria.</div>
        </div>
        """, unsafe_allow_html=True)

def show_contextflow_integrator():
    """Show the ContextFlow Integrator page with SmartBrief v3 functionality"""
    st.markdown('<h1 class="main-header">🔄 ContextFlow Integrator</h1>', unsafe_allow_html=True)
    st.markdown('<h2 class="section-header">🤖 SmartBrief v3 - Context-Aware Message Summarization</h2>', unsafe_allow_html=True)
    
    # Sidebar controls for ContextFlow
    with st.sidebar:
        st.header("🔄 ContextFlow Controls")
        
        # Demo mode selection
        demo_mode = st.radio(
            "Select Demo Mode:",
            ["Single Message", "Batch Processing", "Upload JSON", "Context Analysis", "Feedback Analytics", "Performance Test"],
            key="contextflow_demo_mode"
        )
        
        # Platform selection
        platform = st.selectbox(
            "📱 Select Platform",
            ["whatsapp", "email", "instagram", "telegram", "slack", "teams", "discord"],
            help="Choose the platform for the message"
        )
        
        # Context settings
        st.subheader("🧠 Context Settings")
        use_context = st.checkbox("Use Context Awareness", value=True)
        max_context = st.slider("Max Context Messages", 1, 10, 3)
        
        # Update summarizer settings
        st.session_state.smart_summarizer.max_context_messages = max_context
        
        # User ID input
        user_id = st.text_input("👤 User ID", value="demo_user", help="Enter the user identifier")
        
        # Message input (for single message mode)
        message_text = st.text_area(
            "💬 Message Text",
            placeholder="Enter the message content here...",
            help="Enter the original message text",
            value="Hey! Can you send me those photos from yesterday? Need them for my Instagram story ASAP!"
        )
        
        # Process button
        if st.button("🔍 Analyze Message", use_container_width=True):
            if message_text.strip():
                # Create message data
                message_data = {
                    'user_id': user_id,
                    'platform': platform,
                    'message_text': message_text,
                    'timestamp': datetime.now().isoformat(),
                    'message_id': f'single_{datetime.now().timestamp()}'
                }
                
                with st.spinner("Analyzing message..."):
                    result = st.session_state.smart_summarizer.summarize(message_data, use_context=use_context)
                
                # Store in session state
                st.session_state.current_message = message_data
                st.session_state.current_analysis = result
                
                st.success("✅ Analysis Complete!")
                st.rerun()
            else:
                st.error("❌ Please enter a message text")
        
        # Demo button
        if st.button("🎯 Load Demo Data", use_container_width=True):
            # Create demo tasks
            demo_summaries = [
                {
                    "user_id": "demo_user",
                    "platform": "whatsapp",
                    "message_text": "Can we meet at 4 pm tomorrow to finalize the slides?",
                    "timestamp": datetime.now().isoformat(),
                    "summary": "Request for a meeting to finalize slides.",
                    "type": "meeting"
                },
                {
                    "user_id": "demo_user",
                    "platform": "email",
                    "message_text": "Please don't forget to send the quarterly report by Friday. It's urgent!",
                    "timestamp": datetime.now().isoformat(),
                    "summary": "Reminder to send quarterly report by Friday.",
                    "type": "reminder"
                },
                {
                    "user_id": "demo_user2",
                    "platform": "instagram",
                    "message_text": "Hey! How's the project going? Any updates?",
                    "timestamp": datetime.now().isoformat(),
                    "summary": "Inquiry about project status and updates.",
                    "type": "follow_up"
                }
            ]
            
            with st.spinner("🎯 Loading demo data..."):
                for summary in demo_summaries:
                    result = st.session_state.flow_handler.process_platform_summary(summary)
                    if result['success']:
                        st.session_state.contextflow_tasks.append(result['task_entry'])
                
                st.success("✅ Demo data loaded successfully!")
                st.rerun()
        
        # Clear tasks button
        if st.button("🗑️ Clear All Tasks", use_container_width=True):
            st.session_state.contextflow_tasks = []
            st.session_state.processed_messages = []
            st.session_state.current_message = None
            st.session_state.current_analysis = None
            st.success("🗑️ All data cleared!")
            st.rerun()
    
    # Main content area based on demo mode
    if demo_mode == "Single Message":
        st.header("📝 Single Message Analysis")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Display results if they exist in session state
            if (hasattr(st.session_state, 'current_message') and 
                hasattr(st.session_state, 'current_analysis') and 
                st.session_state.current_message is not None and 
                st.session_state.current_analysis is not None):
                display_smartbrief_result(st.session_state.current_message, st.session_state.current_analysis, 0)
                
                # Add a button to clear results
                if st.button("🗑 Clear Results"):
                    if hasattr(st.session_state, 'current_message'):
                        st.session_state.current_message = None
                    if hasattr(st.session_state, 'current_analysis'):
                        st.session_state.current_analysis = None
                    st.rerun()
            else:
                st.info("👆 Use the sidebar to analyze a message")
        
        with col2:
            st.subheader("📊 Quick Stats")
            stats = st.session_state.smart_summarizer.get_stats()
            
            st.metric("Messages Processed", stats['processed'])
            st.metric("Context Usage Rate", f"{stats['context_usage_rate']:.1%}")
            st.metric("Unique Users", stats['unique_users'])
            
            if stats['platforms']:
                st.write("*Platform Distribution:*")
                for platform, count in stats['platforms'].items():
                    st.write(f"• {platform}: {count}")
            
            if stats['intents']:
                st.write("*Intent Distribution:*")
                for intent, count in stats['intents'].items():
                    st.write(f"• {intent}: {count}")
    
    elif demo_mode == "Batch Processing":
        st.header("📦 Batch Message Processing")
        
        # Load sample messages
        sample_messages = load_sample_messages()
        
        # Filter by platform if selected
        if platform != 'All':
            sample_messages = [msg for msg in sample_messages if msg['platform'] == platform]
        
        st.write(f"*Sample Dataset:* {len(sample_messages)} messages")
        
        # Show sample messages preview
        with st.expander("📋 Preview Sample Messages"):
            for i, msg in enumerate(sample_messages[:3]):
                st.write(f"{i+1}. {msg['platform'].title()} ({msg['user_id']}): {msg['message_text']}")
        
        if st.button("🚀 Process All Messages"):
            with st.spinner("Processing messages..."):
                results = st.session_state.smart_summarizer.batch_summarize(sample_messages, use_context=use_context)
            
            st.success(f"✅ Processed {len(results)} messages!")
            
            # Store results for analytics
            st.session_state.processed_messages = list(zip(sample_messages, results))
            
            # Display results
            st.subheader("📋 Processing Results")
            
            for i, (message, result) in enumerate(st.session_state.processed_messages):
                display_smartbrief_result(message, result, i)
                st.markdown("---")
            
            # Analytics
            st.subheader("📊 Analytics Dashboard")
            
            fig_intent, fig_urgency, fig_platform, fig_types = create_analytics_charts(sample_messages, results)
            
            if fig_intent:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.plotly_chart(fig_intent, use_container_width=True)
                    st.plotly_chart(fig_platform, use_container_width=True)
                
                with col2:
                    st.plotly_chart(fig_urgency, use_container_width=True)
                    st.plotly_chart(fig_types, use_container_width=True)
    
    elif demo_mode == "Upload JSON":
        st.header("📁 Upload Your Own Messages")
        
        uploaded_file = st.file_uploader(
            "Choose a JSON file with your messages",
            type=['json'],
            help="Upload a JSON file containing an array of message objects"
        )
        
        if uploaded_file is not None:
            try:
                messages = json.load(uploaded_file)
                
                if not isinstance(messages, list):
                    st.error("JSON file must contain an array of message objects")
                    return
                
                st.success(f"✅ Loaded {len(messages)} messages from file")
                
                # Validate message format
                required_fields = ['user_id', 'platform', 'message_text']
                valid_messages = []
                
                for i, msg in enumerate(messages):
                    if all(field in msg for field in required_fields):
                        if 'timestamp' not in msg:
                            msg['timestamp'] = datetime.now().isoformat()
                        if 'message_id' not in msg:
                            msg['message_id'] = f'uploaded_{i}'
                        valid_messages.append(msg)
                    else:
                        st.warning(f"Message {i+1} missing required fields: {required_fields}")
                
                if valid_messages:
                    st.write(f"*Valid Messages:* {len(valid_messages)}")
                    
                    # Show sample
                    with st.expander("📋 Preview Messages"):
                        st.json(valid_messages[:3])
                    
                    if st.button("🔍 Analyze Uploaded Messages"):
                        with st.spinner("Processing uploaded messages..."):
                            results = st.session_state.smart_summarizer.batch_summarize(valid_messages, use_context=use_context)
                        
                        st.success("✅ Analysis Complete!")
                        
                        # Display results
                        for i, (message, result) in enumerate(zip(valid_messages, results)):
                            display_smartbrief_result(message, result, i)
                            if i < len(valid_messages) - 1:
                                st.markdown("---")
                        
                        # Analytics for uploaded messages
                        st.subheader("📊 Analytics Dashboard")
                        fig_intent, fig_urgency, fig_platform, fig_types = create_analytics_charts(valid_messages, results)
                        
                        if fig_intent:
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.plotly_chart(fig_intent, use_container_width=True)
                                st.plotly_chart(fig_platform, use_container_width=True)
                            
                            with col2:
                                st.plotly_chart(fig_urgency, use_container_width=True)
                                st.plotly_chart(fig_types, use_container_width=True)
                        
                        # Download results
                        results_json = json.dumps(results, indent=2, default=str)
                        st.download_button(
                            label="💾 Download Results (JSON)",
                            data=results_json,
                            file_name=f"smartbrief_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                
            except json.JSONDecodeError:
                st.error("Invalid JSON file. Please check the format.")
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
        
        # Show expected format
        st.subheader("📋 Expected JSON Format")
        st.code("""
[
  {
    "user_id": "user123",
    "platform": "whatsapp",
    "message_text": "Hey! How are you doing?",
    "timestamp": "2025-08-07T10:00:00Z",
    "message_id": "optional_id"
  },
  {
    "user_id": "user456",
    "platform": "email",
    "message_text": "Please review the attached document.",
    "timestamp": "2025-08-07T11:00:00Z"
  }
]
        """, language="json")
    
    elif demo_mode == "Context Analysis":
        st.header("🧠 Context Awareness Demo")
        
        st.write("This demo shows how SmartBrief v3 uses conversation context to improve analysis.")
        
        # Predefined conversation flow
        conversation_flow = [
            {
                'user_id': 'demo_user',
                'platform': 'email',
                'message_text': 'I will send the quarterly report tonight after the meeting.',
                'timestamp': '2025-08-07T09:00:00Z',
                'step': 1,
                'description': 'Initial commitment'
            },
            {
                'user_id': 'demo_user',
                'platform': 'email',
                'message_text': 'Hey, did the report get done?',
                'timestamp': '2025-08-07T16:45:00Z',
                'step': 2,
                'description': 'Follow-up question'
            },
            {
                'user_id': 'demo_user',
                'platform': 'email',
                'message_text': 'The board meeting is tomorrow and we still need the report ASAP!',
                'timestamp': '2025-08-07T18:00:00Z',
                'step': 3,
                'description': 'Urgent escalation'
            }
        ]
        
        st.subheader("📱 Conversation Flow")
        
        # Process conversation step by step
        for msg in conversation_flow:
            st.write(f"*Step {msg['step']}: {msg['description']}*")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"💬 Message: {msg['message_text']}")
            
            with col2:
                if st.button(f"Analyze Step {msg['step']}", key=f"analyze_{msg['step']}"):
                    result = st.session_state.smart_summarizer.summarize(msg, use_context=True)
                    
                    st.write(f"*Summary:* {result['summary']}")
                    st.write(f"*Type:* {result['type']} | *Intent:* {result['intent']} | *Urgency:* {result['urgency']}")
                    st.write(f"*Context Used:* {'Yes' if result['context_used'] else 'No'}")
                    
                    if result['context_used']:
                        st.success("🧠 Context awareness active!")
                    
                    with st.expander("Detailed Analysis"):
                        for reason in result['reasoning']:
                            st.write(f"• {reason}")
            
            st.markdown("---")
        
        # Context statistics
        st.subheader("📊 Context Statistics")
        context_stats = st.session_state.smart_summarizer.get_stats()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Context Entries", context_stats['total_context_entries'])
        with col2:
            st.metric("Context Usage Rate", f"{context_stats['context_usage_rate']:.1%}")
        with col3:
            st.metric("Unique Users", context_stats['unique_users'])
    
    elif demo_mode == "Feedback Analytics":
        st.header("📊 Feedback Analytics Dashboard")
        
        # Get feedback analytics
        analytics = st.session_state.feedback_collector.get_feedback_analytics()
        
        # Overall metrics
        st.subheader("📈 Overall Performance")
        
        col1, col2, col3, col4 = st.columns(4)
        
        overall_metrics = analytics.get('overall_metrics', {})
        
        with col1:
            st.metric("Total Feedback", overall_metrics.get('total_feedback', 0))
        with col2:
            st.metric("Positive Feedback", overall_metrics.get('positive_feedback', 0))
        with col3:
            st.metric("Negative Feedback", overall_metrics.get('negative_feedback', 0))
        with col4:
            satisfaction_rate = overall_metrics.get('satisfaction_rate', 0)
            st.metric("Satisfaction Rate", f"{satisfaction_rate:.1%}")
        
        # Platform performance
        st.subheader("🔧 Platform Performance")
        
        platform_performance = analytics.get('platform_performance', {})
        if platform_performance:
            platform_df = pd.DataFrame.from_dict(platform_performance, orient='index')
            
            fig_platform_satisfaction = px.bar(
                x=platform_df.index,
                y=platform_df['satisfaction_rate'],
                title="Satisfaction Rate by Platform",
                labels={'x': 'Platform', 'y': 'Satisfaction Rate'}
            )
            
            st.plotly_chart(fig_platform_satisfaction, use_container_width=True)
        else:
            st.info("No platform feedback data available yet. Process some messages and provide feedback!")
        
        # Category performance
        st.subheader("📋 Category Performance")
        
        category_performance = analytics.get('category_performance', {})
        if category_performance:
            category_df = pd.DataFrame.from_dict(category_performance, orient='index')
            
            fig_category_performance = px.bar(
                x=category_df.index,
                y=category_df['average'],
                title="Average Rating by Category",
                labels={'x': 'Category', 'y': 'Average Rating'}
            )
            
            st.plotly_chart(fig_category_performance, use_container_width=True)
        else:
            st.info("No category feedback data available yet.")
        
        # Recent feedback
        st.subheader("📝 Recent Feedback")
        
        recent_feedback = analytics.get('recent_feedback', [])
        if recent_feedback:
            for feedback in recent_feedback[-5:]:  # Show last 5
                feedback_class = "feedback-positive" if feedback.get('feedback_score', 0) > 0 else "feedback-negative" if feedback.get('feedback_score', 0) < 0 else ""
                
                with st.expander(f"Feedback from {feedback.get('user_id', 'Unknown')} - {feedback.get('platform', 'Unknown')}"):
                    st.markdown(f"""
                    <div class="{feedback_class}" style="padding: 10px; border-radius: 5px; margin: 5px 0;">
                        <p><strong>Original:</strong> {feedback.get('original_text', '')[:100]}...</p>
                        <p><strong>Summary:</strong> {feedback.get('generated_summary', '')}</p>
                        <p><strong>Score:</strong> {feedback.get('feedback_score', 0)}</p>
                        {f"<p><strong>Comment:</strong> {feedback.get('feedback_comment', '')}</p>" if feedback.get('feedback_comment') else ""}
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No recent feedback available.")
        
        # Improvement suggestions
        st.subheader("💡 Improvement Suggestions")
        
        suggestions = analytics.get('improvement_suggestions', [])
        if suggestions:
            for suggestion in suggestions:
                st.write(f"• {suggestion}")
        else:
            st.success("✅ No specific improvements needed based on current feedback!")
    
    elif demo_mode == "Performance Test":
        st.header("🚀 Performance Testing")
        
        st.write("Test SmartBrief v3 performance with different message volumes and platform types.")
        
        # Performance test settings
        col1, col2 = st.columns(2)
        
        with col1:
            test_size = st.selectbox("Test Size:", [10, 50, 100, 500, 1000])
            test_platforms = st.multiselect(
                "Platforms to Test:", 
                ['whatsapp', 'email', 'slack', 'teams', 'instagram'],
                default=['whatsapp', 'email']
            )
        
        with col2:
            include_context = st.checkbox("Include Context Processing", value=True)
            show_progress = st.checkbox("Show Progress", value=True)
        
        if st.button("🏃‍♂ Run Performance Test"):
            # Generate test messages
            import random
            
            test_messages = []
            sample_texts = [
                "Can you help me with this urgent issue?",
                "Thanks for your help yesterday!",
                "Meeting scheduled for tomorrow at 2 PM",
                "The system is not working properly",
                "Please review the attached document",
                "What time should we meet?",
                "FYI - server maintenance tonight",
                "Any updates on the project status?",
                "yo whats up? party tonight!",
                "love ur latest post! 😍 where did u get that dress?",
                "Hey, did the report get done?",
                "This is urgent - need response ASAP!"
            ]
            
            for i in range(test_size):
                platform = random.choice(test_platforms)
                text = random.choice(sample_texts)
                
                test_messages.append({
                    'user_id': f'test_user_{i % 20}',  # 20 different users
                    'platform': platform,
                    'message_text': f"{text} (Test message {i+1})",
                    'timestamp': (datetime.now() - timedelta(minutes=i)).isoformat(),
                    'message_id': f'perf_test_{i}'
                })
            
            # Run performance test
            import time
            
            start_time = time.time()
            
            if show_progress:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                results = []
                for i, message in enumerate(test_messages):
                    result = st.session_state.smart_summarizer.summarize(message, use_context=include_context)
                    results.append(result)
                    
                    # Update progress
                    progress = (i + 1) / len(test_messages)
                    progress_bar.progress(progress)
                    status_text.text(f"Processing message {i+1}/{len(test_messages)}")
            else:
                with st.spinner("Running performance test..."):
                    results = st.session_state.smart_summarizer.batch_summarize(test_messages, use_context=include_context)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            # Display results
            st.success("✅ Performance Test Complete!")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Messages Processed", len(results))
            with col2:
                st.metric("Total Time", f"{processing_time:.2f}s")
            with col3:
                st.metric("Avg per Message", f"{processing_time/len(results)*1000:.1f}ms")
            with col4:
                st.metric("Messages/Second", f"{len(results)/processing_time:.1f}")
            
            # Performance breakdown
            st.subheader("📊 Performance Breakdown")
            
            # Calculate distributions from messages and results
            intent_counts = {}
            urgency_counts = {}
            type_counts = {}
            platform_counts = {}
            
            for result in results:
                intent_counts[result['intent']] = intent_counts.get(result['intent'], 0) + 1
                urgency_counts[result['urgency']] = urgency_counts.get(result['urgency'], 0) + 1
                type_counts[result['type']] = type_counts.get(result['type'], 0) + 1
            
            for message in test_messages:
                platform_counts[message['platform']] = platform_counts.get(message['platform'], 0) + 1
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.write("*Intent Distribution:*")
                for intent, count in intent_counts.items():
                    st.write(f"• {intent}: {count}")
            
            with col2:
                st.write("*Urgency Distribution:*")
                for urgency, count in urgency_counts.items():
                    st.write(f"• {urgency}: {count}")
            
            with col3:
                st.write("*Type Distribution:*")
                for msg_type, count in type_counts.items():
                    st.write(f"• {msg_type}: {count}")
            
            with col4:
                st.write("*Platform Distribution:*")
                for platform, count in platform_counts.items():
                    st.write(f"• {platform}: {count}")
            
            # Accuracy metrics
            st.subheader("📈 Accuracy Metrics")
            
            high_confidence = sum(1 for r in results if r['confidence'] > 0.7)
            context_usage = sum(1 for r in results if r['context_used'])
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("High Confidence", f"{high_confidence/len(results):.1%}")
            with col2:
                st.metric("Context Usage", f"{context_usage/len(results):.1%}")
            with col3:
                avg_confidence = sum(r['confidence'] for r in results) / len(results)
                st.metric("Avg Confidence", f"{avg_confidence:.2f}")
            
            # Performance test analytics charts
            st.subheader("📊 Performance Test Analytics")
            fig_intent, fig_urgency, fig_platform, fig_types = create_analytics_charts(test_messages, results)
            
            if fig_intent:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.plotly_chart(fig_intent, use_container_width=True)
                    st.plotly_chart(fig_platform, use_container_width=True)
                
                with col2:
                    st.plotly_chart(fig_urgency, use_container_width=True)
                    st.plotly_chart(fig_types, use_container_width=True)
    
    # Original ContextFlow Task Queue (for backward compatibility)
    st.markdown('<h2 class="section-header">📋 ContextFlow Task Queue</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        
        if st.session_state.contextflow_tasks:
            # Group tasks by user
            user_tasks = {}
            for task in st.session_state.contextflow_tasks:
                user_id = task['user_id']
                if user_id not in user_tasks:
                    user_tasks[user_id] = []
                user_tasks[user_id].append(task)
            
            # Display tasks by user
            for user_id, tasks in user_tasks.items():
                st.markdown(f"### 👤 {user_id} ({len(tasks)} tasks)")
                
                for task in tasks:
                    # Task card
                    with st.container():
                        st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                    border-radius: 15px; padding: 1.5rem; margin: 1rem 0; color: white;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                                <h4 style="margin: 0; color: white;">📋 {task['task_type'].upper()}</h4>
                                <span style="background: rgba(255,255,255,0.2); padding: 0.3rem 0.8rem; border-radius: 10px; font-size: 0.8rem;">
                                    {task['platform']}
                                </span>
                            </div>
                            <p style="margin: 0.5rem 0; font-size: 1.1rem;"><strong>{task['task_summary']}</strong></p>
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
                                <span>Status: <strong>{task['status']}</strong></span>
                                <span>Priority: <strong>{task['priority']}</strong></span>
                                <span>Confidence: <strong>{task['confidence']:.2f}</strong></span>
                            </div>
                            {f'<div style="margin-top: 0.5rem; font-size: 0.9rem;">📅 Scheduled: {task["scheduled_for"]}</div>' if task['scheduled_for'] else ''}
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Task actions
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            if st.button(f"✅ Complete", key=f"complete_{task['task_id']}", use_container_width=True):
                                result = st.session_state.flow_handler.update_task_status(
                                    user_id=task['user_id'],
                                    task_id=task['task_id'],
                                    new_status="completed",
                                    completion_notes="Completed via dashboard"
                                )
                                if result['success']:
                                    st.success("✅ Task completed!")
                                    st.rerun()
                        
                        with col2:
                            if st.button(f"⏰ Reschedule", key=f"reschedule_{task['task_id']}", use_container_width=True):
                                st.info("🔄 Rescheduling feature coming soon!")
                        
                        with col3:
                            if st.button(f"❌ Cancel", key=f"cancel_{task['task_id']}", use_container_width=True):
                                result = st.session_state.flow_handler.update_task_status(
                                    user_id=task['user_id'],
                                    task_id=task['task_id'],
                                    new_status="cancelled"
                                )
                                if result['success']:
                                    st.success("❌ Task cancelled!")
                                    st.rerun()
        else:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); 
                        border-radius: 15px; padding: 2rem; text-align: center; color: #666;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">📋</div>
                <h3>No tasks yet</h3>
                <p>Process a message from the sidebar to create your first task!</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown('<h2 class="section-header">📊 Statistics</h2>', unsafe_allow_html=True)
        
        # Get system statistics
        stats = st.session_state.flow_handler.get_system_statistics()
        
        # Display key metrics
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                    border-radius: 15px; padding: 1.5rem; color: white; margin-bottom: 1rem;">
            <h4 style="margin: 0 0 1rem 0; color: white;">👥 Users</h4>
            <div style="font-size: 2rem; font-weight: bold;">{stats['total_users']}</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    border-radius: 15px; padding: 1.5rem; color: white; margin-bottom: 1rem;">
            <h4 style="margin: 0 0 1rem 0; color: white;">📋 Tasks</h4>
            <div style="font-size: 2rem; font-weight: bold;">{stats['total_tasks']}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Platform distribution
        if stats['platform_distribution']:
            st.markdown('<h4 style="margin-top: 2rem;">📱 Platform Distribution</h4>', unsafe_allow_html=True)
            platform_data = pd.DataFrame([
                {'Platform': k, 'Count': v} 
                for k, v in stats['platform_distribution'].items()
            ])
            
            fig = px.pie(platform_data, values='Count', names='Platform', 
                        title="Tasks by Platform")
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        # Status distribution
        if stats['status_distribution']:
            st.markdown('<h4 style="margin-top: 2rem;">📊 Status Distribution</h4>', unsafe_allow_html=True)
            status_data = pd.DataFrame([
                {'Status': k, 'Count': v} 
                for k, v in stats['status_distribution'].items()
            ])
            
            fig = px.bar(status_data, x='Status', y='Count', 
                        title="Tasks by Status",
                        color='Status')
            st.plotly_chart(fig, use_container_width=True)
    
    # Action logs section
    st.markdown('<h2 class="section-header">📝 Recent Actions</h2>', unsafe_allow_html=True)
    
    # Get recent action logs
    action_logger = st.session_state.flow_handler.action_logger
    recent_logs = action_logger.get_recent_logs(hours=24)
    
    if recent_logs:
        for log in recent_logs[-5:]:  # Show last 5 logs
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); 
                        border-radius: 10px; padding: 1rem; margin: 0.5rem 0; color: #2c3e50;">
                <div style="font-size: 0.9rem; color: #666;">{log['timestamp'][:19]}</div>
                <div style="font-weight: bold;">👤 {log['user_id']} - {log['action_type']}</div>
                <div>📱 {log['platform']} - {log['details'].get('task_type', 'N/A')}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); 
                    border-radius: 15px; padding: 1rem; text-align: center; color: #666;">
            No recent actions
        </div>
        """, unsafe_allow_html=True)

def load_sample_messages():
    """Load sample messages for demonstration with different platform styles."""
    return [
        # Email style - formal
        {
            'user_id': 'alice_work',
            'platform': 'email',
            'message_text': 'Hi team, please review the quarterly budget proposal attached. Need feedback by Friday for the board meeting.',
            'timestamp': '2025-08-07T09:00:00Z',
            'message_id': 'msg_001'
        },
        # WhatsApp style - casual
        {
            'user_id': 'bob_friend',
            'platform': 'whatsapp',
            'message_text': 'yo whats up? party tonight at 8pm, u coming?',
            'timestamp': '2025-08-07T14:30:00Z',
            'message_id': 'msg_002'
        },
        # Follow-up email
        {
            'user_id': 'alice_work',
            'platform': 'email',
            'message_text': 'Hey, did the report get done? The board meeting is tomorrow!',
            'timestamp': '2025-08-07T16:45:00Z',
            'message_id': 'msg_003'
        },
        # Slack style - work urgent
        {
            'user_id': 'customer_support',
            'platform': 'slack',
            'message_text': 'The login system is down again. Multiple customers are complaining. This is urgent!',
            'timestamp': '2025-08-07T11:15:00Z',
            'message_id': 'msg_004'
        },
        # Instagram DM style - casual with emojis
        {
            'user_id': 'fashion_influencer',
            'platform': 'instagram',
            'message_text': 'love ur latest post! 😍 where did u get that dress?',
            'timestamp': '2025-08-07T08:20:00Z',
            'message_id': 'msg_005'
        },
        # Teams style - professional
        {
            'user_id': 'project_manager',
            'platform': 'teams',
            'message_text': 'Can we schedule a quick standup for tomorrow at 10 AM? Need to discuss the sprint planning.',
            'timestamp': '2025-08-07T17:10:00Z',
            'message_id': 'msg_006'
        },
        # WhatsApp follow-up
        {
            'user_id': 'bob_friend',
            'platform': 'whatsapp',
            'message_text': 'did u see my message about the party? need headcount for food!',
            'timestamp': '2025-08-07T18:00:00Z',
            'message_id': 'msg_007'
        }
    ]

def create_analytics_charts(messages, results):
    """Create analytics charts from processed messages and results."""
    if not results or not messages:
        return None, None, None, None
    
    # Combine message and result data
    combined_data = []
    for message, result in zip(messages, results):
        combined_data.append({
            'platform': message['platform'],
            'user_id': message['user_id'],
            'intent': result['intent'],
            'urgency': result['urgency'],
            'type': result['type'],
            'confidence': result['confidence'],
            'context_used': result['context_used']
        })
    
    df = pd.DataFrame(combined_data)
    
    # Intent distribution
    intent_counts = df['intent'].value_counts()
    fig_intent = px.pie(
        values=intent_counts.values,
        names=intent_counts.index,
        title="Intent Distribution",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    # Urgency distribution
    urgency_counts = df['urgency'].value_counts()
    urgency_colors = {'high': '#ff4444', 'medium': '#ffaa44', 'low': '#44ff44'}
    fig_urgency = px.bar(
        x=urgency_counts.index,
        y=urgency_counts.values,
        title="Urgency Levels",
        color=urgency_counts.index,
        color_discrete_map=urgency_colors
    )
    
    # Platform distribution
    platform_counts = df['platform'].value_counts()
    fig_platform = px.bar(
        x=platform_counts.index,
        y=platform_counts.values,
        title="Messages by Platform",
        color=platform_counts.index,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    
    # Message type distribution
    type_counts = df['type'].value_counts()
    fig_types = px.bar(
        x=type_counts.index,
        y=type_counts.values,
        title="Message Types",
        color=type_counts.index,
        color_discrete_sequence=px.colors.qualitative.Dark2
    )
    
    return fig_intent, fig_urgency, fig_platform, fig_types

def display_smartbrief_result(message, result, index):
    """Display a message and its SmartBrief v3 analysis result with feedback option."""
    with st.container():
        # Create columns for layout
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Message content with better visibility
            st.markdown(f"""
            <div class="metric-card platform-{message['platform']}">
                <h4>📱 {message['platform'].title()} - {message['user_id']}</h4>
                <p><strong>Message:</strong> {message['message_text']}</p>
                <p><strong>Summary:</strong> {result['summary']}</p>
                <p><strong>Type:</strong> {result['type'].title()}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            # Analysis results with better visibility
            urgency_color = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}[result['urgency']]
            
            st.markdown(f"""
            <div class="metric-card intent-{result['urgency']}">
                <p><strong>🎯 Intent:</strong> {result['intent'].title()}</p>
                <p><strong>{urgency_color} Urgency:</strong> {result['urgency'].title()}</p>
                <p><strong>🎲 Confidence:</strong> {result['confidence']:.2f}</p>
                <p><strong>🧠 Context:</strong> {'Yes' if result['context_used'] else 'No'}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Expandable reasoning and feedback
        with st.expander(f"🔍 Analysis Details & Feedback - Message {index + 1}"):
            col_details, col_feedback = st.columns([1, 1])
            
            with col_details:
                st.write("*Reasoning:*")
                for reason in result['reasoning']:
                    st.write(f"• {reason}")
                
                if result.get('platform_optimized'):
                    st.success("✅ Platform-optimized summary generated")
                
                st.json({
                    'intent': result['intent'],
                    'urgency': result['urgency'],
                    'type': result['type'],
                    'confidence': result['confidence'],
                    'context_used': result['context_used']
                })
            
            with col_feedback:
                st.write("📝 Provide Feedback:")
                
                # Check if feedback already submitted for this message
                feedback_key = f"feedback_{index}_{message.get('message_id', index)}"
                
                if feedback_key not in st.session_state.feedback_submitted:
                    # Create a form for feedback to prevent disappearing
                    with st.form(f"feedback_form_{index}"):
                        feedback_score = st.selectbox(
                            "Rate this summary:",
                            options=[1, 0, -1],
                            format_func=lambda x: {1: "👍 Good", 0: "😐 Neutral", -1: "👎 Poor"}[x],
                            key=f"feedback_score_{index}"
                        )
                        
                        feedback_comment = st.text_area(
                            "Optional comment:",
                            key=f"feedback_comment_{index}",
                            height=60
                        )
                        
                        # Category ratings
                        st.write("*Category Ratings:*")
                        summary_rating = st.selectbox(
                            "Summary Quality:",
                            options=[1, 0, -1],
                            format_func=lambda x: {1: "Good", 0: "Neutral", -1: "Poor"}[x],
                            key=f"summary_rating_{index}"
                        )
                        
                        intent_rating = st.selectbox(
                            "Intent Detection:",
                            options=[1, 0, -1],
                            format_func=lambda x: {1: "Good", 0: "Neutral", -1: "Poor"}[x],
                            key=f"intent_rating_{index}"
                        )
                        
                        urgency_rating = st.selectbox(
                            "Urgency Assessment:",
                            options=[1, 0, -1],
                            format_func=lambda x: {1: "Good", 0: "Neutral", -1: "Poor"}[x],
                            key=f"urgency_rating_{index}"
                        )
                        
                        # Submit button inside form
                        submitted = st.form_submit_button("Submit Feedback")
                        
                        if submitted:
                            success = st.session_state.feedback_collector.collect_feedback(
                                message_id=message.get('message_id', f'msg_{index}'),
                                user_id=message['user_id'],
                                platform=message['platform'],
                                original_text=message['message_text'],
                                generated_summary=result['summary'],
                                feedback_score=feedback_score,
                                feedback_comment=feedback_comment,
                                category_ratings={
                                    'summary_quality': summary_rating,
                                    'intent_detection': intent_rating,
                                    'urgency_level': urgency_rating
                                }
                            )
                            
                            if success:
                                st.success("✅ Feedback submitted successfully!")
                                # Store in context loader as well
                                st.session_state.context_loader.add_message(message, result)
                                # Mark as submitted
                                st.session_state.feedback_submitted[feedback_key] = True
                                st.rerun()
                            else:
                                st.error("❌ Failed to submit feedback")
                else:
                    st.success("✅ Feedback already submitted for this message!")

# Navigation
st.sidebar.divider()
page = st.sidebar.selectbox(
    "Navigation",
    ["🏠 Inbox", "📊 Dashboard", "🔄 ContextFlow", "🕵️ Stealth Logs", "📝 Feedback History"]
)

if page == "🏠 Inbox":
    main()
elif page == "📊 Dashboard":
    show_dashboard()
elif page == "🔄 ContextFlow":
    show_contextflow_integrator()
elif page == "🕵️ Stealth Logs":
    show_stealth_logs()
elif page == "📝 Feedback History":
    show_feedback_history()

# Footer
st.sidebar.divider()
st.sidebar.markdown("""
<div style="text-align: center; color: #666; font-size: 0.8rem;">
    🧠 Daily Cognitive Agent<br>
    Powered by Reinforcement Learning
</div>
""", unsafe_allow_html=True)