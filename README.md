# 🧠 Daily Cognitive Agent - Platform-Smart Cognitive Agent

A sophisticated multi-platform cognitive agent that processes contextual inputs from email, WhatsApp, and Instagram platforms. The system uses Seeya's SmartBrief v2 summaries to classify tasks, update schedules, recommend actions, and maintain comprehensive user context across platforms.

## 🌟 Core Features

### 🔄 ContextFlow Integrator
- **Multi-Platform Processing**: Email, WhatsApp, Instagram support
- **SmartBrief v2 Integration**: Processes structured summaries from Seeya's agent
- **Task Classification**: Automatic categorization (meeting, reminder, follow-up, task, question)
- **Intelligent Scheduling**: Natural language datetime parsing and suggestions
- **Context Tracking**: Per-user behavior patterns and platform usage trends

### 📧 Email Analysis & Processing
- **Real-time email generation** with realistic content
- **Gmail API integration** for real email fetching
- **Priority levels** and attachment simulation
- **Cognitive agent predictions** with reinforcement learning

### 🤖 Cognitive Agent
- **Reinforcement Learning** with Q-learning algorithm
- **Epsilon-greedy exploration** for balanced learning
- **Sender pattern recognition** and memory
- **Keyword-based learning** from email content
- **Confidence scoring** with explanations

### 📊 Task Management System
- **Task Queue Management**: Per-user task organization with unique IDs
- **Status Tracking**: pending, scheduled, completed, cancelled
- **Priority Assessment**: Based on urgency keywords and content analysis
- **Scheduling Integration**: Automatic datetime parsing and conflict detection

### 🧠 Context Tracking
- **User Behavior Analysis**: Tracks message patterns and preferences
- **Platform Usage Trends**: Monitors which platforms users prefer
- **Task Type Distribution**: Analyzes frequency per user
- **Activity Monitoring**: Tracks engagement and activity levels

### 📈 Action Logging & Analytics
- **Comprehensive Logging**: All actions logged for review
- **Structured Reports**: Detailed action reports with metadata
- **Performance Analytics**: System performance and user satisfaction tracking
- **Audit Trail**: Complete compliance trail for all actions

### 🕵️ Creative Stealth Add-on
- **Steganography**: Embed agent confidence data in transparent PNG images
- **Emoji-based triggers**: Visual indicators for agent behavior
- **Hidden data extraction** from image metadata
- **Stealth logging** with embedded information

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone or download** the project files to your local machine

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure environment** (optional):
   - Edit `env_configuration.env` for email integration
   - Add your Gmail credentials for real email fetching

4. **Run the application**:
```bash
streamlit run app.py
```

5. **Open your browser** and navigate to `http://localhost:8501`

## 🎯 How to Use

### 1. ContextFlow Integration (Main Feature)

#### Single Message Analysis
1. Go to **🔄 ContextFlow** in the sidebar
2. Select **"Single Message Analysis"**
3. Choose platform (Email, WhatsApp, Instagram)
4. Enter message text (e.g., "Can we meet at 4 pm tomorrow?")
5. Click **"Analyze Message"**
6. View task classification, scheduling suggestions, and context updates

#### Batch Processing
1. Select **"Batch Processing"** mode
2. Choose platform filter (optional)
3. Click **"Process All Messages"**
4. View comprehensive results and analytics

#### Upload Custom Data
1. Select **"Upload JSON"** mode
2. Upload your JSON file with message data
3. Format according to SmartBrief v2 specification
4. Process and analyze your data

### 2. Email Analysis (Legacy Feature)
- Click **"📧 Generate New Email"** to create a single email
- Click **"📬 Generate Inbox (10 emails)"** to create multiple emails
- Review agent predictions and provide feedback
- Monitor learning progress in the dashboard

### 3. Dashboard & Analytics
- **📊 Dashboard**: View system statistics, task queue, and user context
- **🕵️ Stealth Logs**: View embedded data and steganography features
- **📝 Feedback History**: Review detailed interaction logs

## 📥 Input Format

### SmartBrief v2 Summary Structure
```json
{
  "user_id": "abc123",
  "platform": "whatsapp",
  "message_text": "Can we meet at 4 pm tomorrow to finalize the slides?",
  "timestamp": "2025-08-05T12:30:00Z",
  "summary": "Request for a meeting to finalize slides.",
  "type": "meeting"
}
```

### Required Fields
- `user_id`: Unique identifier for the user
- `platform`: Source platform (email, whatsapp, instagram, etc.)
- `message_text`: Original message content
- `timestamp`: ISO 8601 timestamp
- `summary`: Brief summary of the message
- `type`: Message type classification

## 📤 Output Format

### Task Queue Entry
```json
{
  "user_id": "abc123",
  "task_id": "task789",
  "platform": "whatsapp",
  "task_summary": "Finalize slides",
  "task_type": "meeting",
  "scheduled_for": "2025-08-06T16:00:00Z",
  "status": "pending",
  "priority": "medium",
  "confidence": 0.85,
  "created_at": "2025-08-05T12:30:00Z"
}
```

## 🏗️ Architecture

### Core Components

```
ContextFlow Integrator
├── flow_handler.py          # Main orchestrator
├── context_tracker.py       # User context management
├── task_classifier.py       # Task classification engine
├── schedule_manager.py      # Scheduling and time parsing
├── action_logger.py         # Action logging and reporting
└── data/                    # Persistent storage
    ├── task_queue.json      # Task queue per user
    ├── context.json         # User context data
    ├── schedules.json       # Scheduling data
    └── action_logs.json     # Action logs
```

### Data Flow

1. **Input Processing**: Platform summaries from Seeya's SmartBrief v2
2. **Context Update**: Update user context with new information
3. **Task Classification**: Analyze and classify the task
4. **Scheduling**: Extract and suggest scheduling information
5. **Task Creation**: Create task entry in queue
6. **Action Logging**: Log the action for tracking
7. **Response**: Return structured response with task details

## 🔧 Configuration

### Environment Variables (`env_configuration.env`)
```env
# Email Configuration
EMAIL_USERNAME=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
IMAP_SERVER=imap.gmail.com
IMAP_PORT=993

# Email Processing Settings
EMAIL_FETCH_INTERVAL=300
EMAIL_MAX_FETCH=50
EMAIL_SUMMARY_ENABLED=true
EMAIL_AUTO_CLASSIFY=true

# WhatsApp Configuration
WHATSAPP_API_KEY=your_whatsapp_api_key
WHATSAPP_WEBHOOK_URL=your_webhook_url

# Instagram Configuration
INSTAGRAM_ACCESS_TOKEN=your_instagram_token
INSTAGRAM_API_VERSION=v18.0
```

### Data Directory
```python
# Custom data directory
flow_handler = FlowHandler("custom_data_path")
```

## 📁 File Structure

```
Daily-Cognitive-Agent-main/
├── app.py                      # Main Streamlit application
├── flow_handler.py             # Main flow handler
├── context_tracker.py          # Context tracking
├── task_classifier.py          # Task classification
├── schedule_manager.py         # Scheduling management
├── action_logger.py            # Action logging
├── cognitive_agent.py          # Reinforcement learning agent
├── email_simulator.py          # Email generation system
├── enhanced_email_fetcher.py   # Enhanced email fetching
├── steganography.py            # Stealth data embedding
├── smart_summarizer_v3.py      # SmartBrief v3 integration
├── test_multi_platform_summaries.py  # Multi-platform tests
├── test_integration_all_platforms.py # Integration tests
├── env_configuration.env       # Environment configuration
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── README_CONTEXTFLOW.md       # ContextFlow documentation
├── CONTEXTFLOW_SUMMARY.md      # Project delivery summary
├── TESTING_SUMMARY.md          # Testing documentation
├── test_inputs/                # Test data
│   └── sample_summaries.json   # Sample summaries
├── test_data/                  # Generated test data
│   ├── task_queue.json         # Task queue
│   ├── context.json            # User context
│   ├── schedules.json          # Schedules
│   └── action_logs.json        # Action logs
└── dashboard_data/             # Dashboard data
    ├── task_queue.json         # Dashboard task queue
    ├── context.json            # Dashboard context
    └── action_logs.json        # Dashboard logs
```

## 🧪 Testing

### Run Comprehensive Tests
```bash
# Multi-platform summary processing
python test_multi_platform_summaries.py

# Integration tests for all platforms
python test_integration_all_platforms.py

# ContextFlow specific tests
python test_contextflow.py
```

### Test Results
- **Queue Creation**: ✅ Working for all platforms
- **Scheduling**: ✅ DateTime parsing functional
- **Type Classification**: ✅ Rule-based classification working
- **Context Tracking**: ✅ User context maintained per platform

## 🎨 UI Features

### Modern Interface
- **Responsive design** with sidebar navigation
- **Real-time updates** without page refresh
- **Interactive charts** with Plotly
- **Color-coded confidence** indicators
- **Expandable task details**

### Dashboard Visualizations
- **Bar charts** for task distribution
- **Pie charts** for platform analysis
- **Line charts** for performance trends
- **Metrics cards** for key statistics

## 🔍 Troubleshooting

### Common Issues

1. **Session State Errors**: Fixed in latest version
2. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

3. **Email Integration**: Configure `env_configuration.env` properly
4. **Task Classification**: Rule-based system has accuracy limitations

### Data Management
- **Clear Data**: Use "Clear All Data" button in ContextFlow
- **Export Data**: Copy JSON files for backup or analysis
- **Import Data**: Replace JSON files to restore previous state

## 🚀 Future Enhancements

- **Advanced NLP**: Integration with spaCy or NLTK
- **Machine Learning**: ML-based task classification
- **Real-time Integration**: Live platform APIs
- **Team Collaboration**: Multi-user support
- **Mobile App**: Native mobile application
- **Advanced Analytics**: Predictive analytics and insights

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

---

**🧠 Daily Cognitive Agent - Platform-Smart Cognitive Agent**  
Powered by ContextFlow Integration & Reinforcement Learning 