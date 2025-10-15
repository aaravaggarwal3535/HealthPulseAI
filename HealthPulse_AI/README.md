# HealthPulse AI - Hospital Management System

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.12+ installed
- Node.js installed
- FastAPI backend running on `http://127.0.0.1:8000`

### Running the Application

#### 1. Start the Backend (FastAPI)
```bash
# Navigate to the main project directory
cd "C:\Coding\Mumbai hack"

# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI server
python main.py
```

The backend will be available at: **http://127.0.0.1:8000**
- API Documentation: **http://127.0.0.1:8000/docs**

#### 2. Start the Frontend (React)
```bash
# Navigate to the frontend directory
cd "C:\Coding\Mumbai hack\HealthPulse_AI"

# Install dependencies (first time only)
npm install

# Start the development server
npm run dev
```

The frontend will be available at: **http://localhost:5173**

### 🎯 How to Use

1. **Open the frontend** in your browser at `http://localhost:5173`
2. **Check API Status** - Green indicator shows backend connection
3. **Enter Hospital Name** - e.g., "AIIMS Delhi", "Apollo Mumbai"
4. **Get Analysis** - AI analyzes patient surge predictions
5. **Chat with Agent** - Ask specific questions about:
   - Staff recommendations ("Which doctors for EMT?")
   - Equipment availability ("What ventilators do we have?")
   - Management advice ("How to handle 20 additional patients?")

### 🔧 Features

- **Real-time API Connection Status** - Shows if backend is connected
- **Hospital Surge Analysis** - Predicts patient count based on weather, AQI, epidemics
- **Interactive Management Chat** - Get specific doctor names and equipment details
- **Responsive Design** - Works on desktop and mobile
- **Professional UI** - Modern gradient design with animations

### 🛠 API Endpoints Used

- `POST /api/analyze` - Hospital analysis
- `POST /api/chat` - Management chat
- `GET /api/hospital-data/staff` - Staff information
- `GET /api/hospital-data/equipment` - Equipment inventory

### 🎨 Tech Stack

**Frontend:**
- React 19 with Vite
- Tailwind CSS for styling
- Custom API helpers for backend communication

**Backend:**
- FastAPI with Python 3.12
- LangChain + LangGraph for AI agent
- Google Gemini LLM
- Real hospital data from CSV files

### 🔍 Example Interactions

**Analysis Phase:**
```
Input: "AIIMS Delhi"
Output: Complete surge analysis with patient predictions
```

**Chat Phase:**
```
User: "Which doctors should I contact for 20 EMT patients?"
Agent: Fetches real doctor names, specializations, and contact details

User: "What equipment do we have for respiratory issues?"
Agent: Shows actual ventilators, oxygen concentrators, availability
```

### 🚨 Troubleshooting

1. **API Connection Failed:**
   - Ensure FastAPI server is running on `http://127.0.0.1:8000`
   - Check if all Python dependencies are installed

2. **Frontend Won't Load:**
   - Run `npm install` in the HealthPulse_AI directory
   - Make sure Node.js is installed

3. **Chat Not Working:**
   - Complete hospital analysis first
   - Check browser console for API errors

### 📱 Mobile Support

The interface is fully responsive and works on mobile devices with touch-optimized controls.

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.
