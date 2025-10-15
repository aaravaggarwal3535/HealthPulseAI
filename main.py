from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import asyncio
from datetime import datetime
import json

# Import the hospital agent components
from hospital_agent import (
    GraphState, 
    process_hospital_workflow, 
    create_hospital_agent,
    llm,
    string_parser
)
from langchain.schema import HumanMessage, AIMessage

# Create hospital agent graph
hospital_graph = create_hospital_agent()

# Create FastAPI app
app = FastAPI(
    title="Hospital Patient Surge Prediction API",
    description="API for hospital patient surge prediction and management using AI agent",
    version="1.0.0"
)

# Add CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class HospitalAnalysisRequest(BaseModel):
    hospital_name: str

class ChatRequest(BaseModel):
    session_id: str
    message: str
    hospital_name: str

class AnalysisResponse(BaseModel):
    session_id: str
    hospital_name: str
    location: str
    predicted_patients: int
    weather_data: Dict[str, Any]
    aqi_data: Dict[str, Any]
    epidemic_info: Dict[str, Any]
    analysis: str
    equipment_summary: str
    staff_summary: str
    status: str

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str

class SessionInfo(BaseModel):
    session_id: str
    hospital_name: str
    predicted_patients: int
    analysis_complete: bool
    last_activity: str

# In-memory session storage (in production, use Redis or database)
active_sessions: Dict[str, GraphState] = {}

def generate_session_id() -> str:
    """Generate a unique session ID"""
    return f"session_{int(datetime.now().timestamp() * 1000)}"

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Hospital Patient Surge Prediction API is running"}

@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_hospital(request: HospitalAnalysisRequest):
    """
    Perform initial hospital analysis for patient surge prediction
    """
    try:
        session_id = generate_session_id()
        
        # Initialize state for hospital analysis
        initial_state = GraphState(
            messages=[HumanMessage(content=request.hospital_name)],
            hospital_name="",
            location="",
            predicted_patients=0,
            weather_data={},
            aqi_data={},
            epidemic_info={},
            analysis="",
            analysis_complete=False,
            chat_context="",
            error=""
        )
        
        # Run the hospital analysis workflow
        result = hospital_graph.invoke(initial_state)
        
        # Ensure analysis_complete is set for chat functionality
        result["analysis_complete"] = True
        
        # Store session for future chat
        active_sessions[session_id] = result
        
        print(f"🔄 Session {session_id} created and stored with analysis_complete: {result.get('analysis_complete')}")
        print(f"📊 Active sessions count: {len(active_sessions)}")
        print(f"🏥 Hospital name in session: {result.get('hospital_name', 'N/A')}")
        
        # Extract analysis components
        analysis_text = result.get("analysis", "")
        
        # Parse the analysis to extract structured data
        hospital_name = result.get("hospital_name", request.hospital_name)
        location = result.get("location", "")
        predicted_patients = result.get("predicted_patients", 0)
        weather_data = result.get("weather_data", {})
        aqi_data = result.get("aqi_data", {})
        epidemic_info = result.get("epidemic_info", {})
        
        # Get equipment and staff summaries from messages
        messages = result.get("messages", [])
        equipment_summary = "Equipment data will be fetched when requested"
        staff_summary = "Staff data will be fetched when requested"
        
        return AnalysisResponse(
            session_id=session_id,
            hospital_name=hospital_name,
            location=location,
            predicted_patients=predicted_patients,
            weather_data=weather_data,
            aqi_data=aqi_data,
            epidemic_info=epidemic_info,
            analysis=analysis_text,
            equipment_summary=equipment_summary,
            staff_summary=staff_summary,
            status="success"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """
    Continue chat conversation with the hospital agent
    """
    try:
        print(f"🔍 Looking for session: {request.session_id}")
        print(f"📊 Available sessions: {list(active_sessions.keys())}")
        
        # Get existing session or create new one
        session_state = active_sessions.get(request.session_id)
        
        if not session_state:
            print(f"❌ Session {request.session_id} not found in active sessions")
            # If no session exists, create a basic one (requires prior analysis)
            raise HTTPException(
                status_code=404, 
                detail="Session not found. Please perform hospital analysis first."
            )
        
        print(f"✅ Session found. Analysis complete: {session_state.get('analysis_complete', False)}")
        print(f"🏥 Hospital in session: {session_state.get('hospital_name', 'N/A')}")
        
        # Add user message to existing conversation
        current_messages = session_state.get("messages", [])
        print(f"💬 Current messages count: {len(current_messages)}")
        updated_messages = current_messages + [HumanMessage(content=request.message)]
        
        # Update state with new message and mark analysis as complete for chat mode
        # Use dictionary format instead of GraphState object to avoid potential issues
        updated_state = {
            "messages": updated_messages,
            "hospital_name": session_state.get("hospital_name", request.hospital_name),
            "location": session_state.get("location", ""),
            "predicted_patients": session_state.get("predicted_patients", 0),
            "weather_data": session_state.get("weather_data", {}),
            "aqi_data": session_state.get("aqi_data", {}),
            "epidemic_info": session_state.get("epidemic_info", {}),
            "analysis": session_state.get("analysis", ""),
            "analysis_complete": True,
            "chat_context": session_state.get("chat_context", ""),
            "error": ""
        }
        
        print(f"🔄 Processing chat message: '{request.message}' for hospital: {updated_state.get('hospital_name')}")
        
        # Process the chat through the hospital workflow
        result = hospital_graph.invoke(updated_state)
        
        # Update session with new state
        active_sessions[request.session_id] = result
        
        # Get the last AI message (response)
        final_messages = result.get("messages", [])
        last_ai_message = None
        
        for msg in reversed(final_messages):
            if isinstance(msg, AIMessage):
                last_ai_message = msg.content
                break
        
        if not last_ai_message:
            print("❌ No AI message found in response")
            print(f"📝 Final messages: {[type(msg).__name__ for msg in final_messages]}")
            raise HTTPException(status_code=500, detail="No response generated")
        
        print(f"✅ Chat response generated successfully")
        return ChatResponse(
            response=last_ai_message,
            session_id=request.session_id,
            timestamp=datetime.now().isoformat()
        )
        
    except HTTPException as he:
        # Re-raise HTTP exceptions as-is
        print(f"🚨 HTTP Exception in chat: {he.detail}")
        raise he
    except Exception as e:
        print(f"🚨 Unexpected error in chat: {str(e)}")
        print(f"🔍 Error type: {type(e).__name__}")
        import traceback
        print(f"📋 Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

@app.get("/api/sessions", response_model=List[SessionInfo])
async def get_active_sessions():
    """
    Get all active chat sessions
    """
    sessions = []
    for session_id, state in active_sessions.items():
        sessions.append(SessionInfo(
            session_id=session_id,
            hospital_name=state.get("hospital_name", ""),
            predicted_patients=state.get("predicted_patients", 0),
            analysis_complete=state.get("analysis_complete", False),
            last_activity=datetime.now().isoformat()
        ))
    return sessions

@app.get("/api/sessions/{session_id}")
async def get_session_info(session_id: str):
    """
    Get information about a specific session
    """
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = active_sessions[session_id]
    return {
        "session_id": session_id,
        "hospital_name": state.get("hospital_name", ""),
        "predicted_patients": state.get("predicted_patients", 0),
        "analysis_complete": state.get("analysis_complete", False),
        "chat_context": state.get("chat_context", ""),
        "message_count": len(state.get("messages", []))
    }

@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a chat session
    """
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del active_sessions[session_id]
    return {"message": f"Session {session_id} deleted successfully"}

@app.post("/api/quick-analysis")
async def quick_hospital_analysis(request: HospitalAnalysisRequest):
    """
    Perform a quick analysis without creating a persistent session
    """
    try:
        # Initialize state for hospital analysis
        initial_state = GraphState(
            messages=[HumanMessage(content=request.hospital_name)],
            hospital_name="",
            location="",
            predicted_patients=0,
            weather_data={},
            aqi_data={},
            epidemic_info={},
            analysis="",
            analysis_complete=False,
            chat_context="",
            error=""
        )
        
        # Run the hospital analysis workflow
        result = hospital_graph.invoke(initial_state)
        
        # Extract key information
        messages = result.get("messages", [])
        last_ai_message = None
        
        for msg in reversed(messages):
            if isinstance(msg, AIMessage):
                last_ai_message = msg.content
                break
        
        return {
            "hospital_name": result.get("hospital_name", request.hospital_name),
            "predicted_patients": result.get("predicted_patients", 0),
            "location": result.get("location", ""),
            "analysis": last_ai_message or "Analysis completed",
            "status": "success"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quick analysis failed: {str(e)}")

@app.get("/api/hospital-data/staff")
async def get_hospital_staff():
    """
    Get current hospital staff data
    """
    try:
        from step_2 import hospital_staff_data
        staff_data = hospital_staff_data()
        
        # Filter for available doctors
        doctors = [staff for staff in staff_data if 'Doctor' in staff['position'] or 'MD' in staff['qualification'] or 'MBBS' in staff['qualification']]
        available_doctors = [staff for staff in doctors if staff['availability'] == 'Yes']
        
        return {
            "total_staff": len(staff_data),
            "total_doctors": len(doctors),
            "available_doctors": len(available_doctors),
            "staff_data": staff_data[:50],  # Return first 50 for performance
            "available_doctors_list": available_doctors[:20]  # First 20 available doctors
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch staff data: {str(e)}")

@app.get("/api/hospital-data/equipment")
async def get_hospital_equipment():
    """
    Get current hospital equipment data
    """
    try:
        from step_2 import hospital_equipment_data
        equipment_data = hospital_equipment_data()
        
        # Filter for critical equipment
        critical_equipment = [eq for eq in equipment_data if any(keyword in eq['equipment'].lower() for keyword in ['defibrillator', 'ventilator', 'oxygen', 'ecg', 'monitor', 'iv', 'pulse'])]
        available_equipment = [eq for eq in equipment_data if eq['current_capacity'] > 0]
        
        return {
            "total_equipment": len(equipment_data),
            "critical_equipment_count": len(critical_equipment),
            "available_equipment_count": len(available_equipment),
            "equipment_data": equipment_data[:50],  # Return first 50 for performance
            "critical_equipment": critical_equipment[:20]  # First 20 critical items
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch equipment data: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Hospital Patient Surge Prediction API...")
    print("📡 Server will be available at: http://localhost:8000")
    print("📚 API Documentation at: http://localhost:8000/docs")
    print("🔄 Press Ctrl+C to stop the server")
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)