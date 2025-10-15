# 🏥 HealthPulse AI - Hospital Patient Surge Prediction System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![React](https://img.shields.io/badge/React-18.3.1-blue.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)

An advanced AI-powered healthcare management system that leverages machine learning to predict patient surges, optimize resource allocation, and provide intelligent recommendations for hospital operations.

## 🚀 Features

### 🔮 **Predictive Analytics**
- **Patient Surge Prediction**: AI-powered forecasting of patient influx using weather data, air quality, and historical patterns
- **Real-time Analysis**: Live monitoring and instant predictions
- **Risk Assessment**: Epidemic risk evaluation and early warning systems

### 💬 **Intelligent Assistant**
- **Interactive Chat Interface**: AI-powered management assistant for operational guidance
- **Staff Recommendations**: Smart suggestions for doctor assignments and staffing
- **Equipment Availability**: Real-time equipment status and allocation recommendations
- **Emergency Protocols**: Automated guidance for surge preparation

### 📊 **Analytics Dashboard**
- **Multi-page Navigation**: Clean, intuitive interface with React Router
- **Performance Metrics**: System analytics and hospital coverage statistics
- **Visual Data Representation**: Charts, graphs, and real-time indicators
- **Responsive Design**: Optimized for desktop and mobile devices

### 🎨 **Modern UI/UX**
- **Glassmorphism Design**: Modern aesthetic with backdrop blur effects
- **Tailwind CSS**: Responsive, utility-first styling
- **Gradient Backgrounds**: Engaging visual design
- **Accessibility**: WCAG compliant interface

## 🏗️ Architecture

### Frontend (React + Vite)
```
src/
├── components/           # Reusable UI components
│   └── Navbar.jsx       # Navigation component
├── pages/               # Page components with React Router
│   ├── Dashboard.jsx    # Main hospital analysis interface
│   ├── Analytics.jsx    # System metrics and performance
│   ├── About.jsx        # Platform information
│   └── Contact.jsx      # Contact and support
├── api.js               # API helper functions
├── App.jsx              # Main app with routing
└── main.jsx             # Application entry point
```

### Backend (FastAPI + LangGraph)
```
├── main.py              # FastAPI server with CORS and endpoints
├── hospital_agent.py    # LangGraph workflow for AI analysis
├── step_2.py           # Utility functions and data processing
├── patient_count_model/ # ML model for patient prediction
└── hospital_data/       # Hospital staff and equipment data
```

## 🛠️ Technology Stack

### Frontend
- **React 18.3.1** - Modern UI library
- **React Router DOM** - Client-side routing
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework

### Backend
- **FastAPI** - High-performance Python web framework
- **LangGraph** - AI workflow orchestration
- **LangChain** - LLM integration and chaining
- **Google Gemini API** - Advanced language model
- **Uvicorn** - ASGI server for FastAPI

### AI & ML
- **Scikit-learn** - Machine learning model
- **Pandas** - Data manipulation and analysis
- **Requests** - HTTP client for API calls
- **Pickle** - Model serialization

## 🚀 Quick Start

### Prerequisites
- **Node.js** (v16 or higher)
- **Python** (v3.8 or higher)
- **npm** or **yarn**
- **Git**

### 1. Clone the Repository
```bash
git clone https://github.com/aaravaggarwal3535/HealthPulseAI.git
cd HealthPulseAI
```

### 2. Backend Setup
```bash
# Install Python dependencies
pip install fastapi uvicorn langchain langchain-google-genai requests python-multipart pandas scikit-learn

# Set up environment variables (create .env file)
echo "GOOGLE_API_KEY=your_gemini_api_key_here" > .env

# Start the FastAPI server
python main.py
```

The backend will be available at `http://127.0.0.1:8000`

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd HealthPulse_AI

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

### API Endpoints
- **Hospital Analysis**: `POST /api/analyze`
- **Chat Interface**: `POST /api/chat`
- **Health Check**: `GET /`

## 📱 Usage

### 1. Hospital Analysis
1. Navigate to the Dashboard page
2. Enter a hospital name (e.g., "AIIMS Delhi", "Apollo Mumbai")
3. Click "Analyze Hospital" to get AI predictions
4. View predicted patient count, status, and detailed analysis

### 2. Management Assistant
1. After hospital analysis, use the chat interface
2. Ask questions about:
   - Staff availability and doctor recommendations
   - Equipment status and allocation
   - Emergency preparation protocols
   - Operational optimization suggestions

### 3. System Analytics
- Visit the Analytics page for system performance metrics
- View hospital coverage statistics
- Monitor API uptime and response times

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit changes**: `git commit -m 'Add amazing feature'`
4. **Push to branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini AI** for advanced language processing
- **LangChain** for AI workflow management
- **FastAPI** for robust backend framework
- **React** and **Tailwind CSS** for modern frontend development

## 📞 Support

For support, email support@healthpulse.ai or join our Slack channel.

## 🚧 Roadmap

- [ ] Multi-hospital dashboard
- [ ] Real-time notifications
- [ ] Mobile app development
- [ ] Advanced ML models
- [ ] Integration with hospital systems
- [ ] Automated reporting features

---

**Built with ❤️ for better healthcare management**