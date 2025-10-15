"""
Hospital Patient Count Prediction Agent using LangGraph

This agent uses LangGraph to orchestrate the workflow of:
1. Getting hospital name from user
2. Fetching location coordinates
3. Getting weather data
4. Getting air quality data
5. Predicting patient count
6. Analyzing potential surge
"""

import json
import requests
from typing import Dict, Any, List
from dataclasses import dataclass
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict
import re
import requests
from urllib.parse import quote

# Import our existing functions
from step_2 import weather, aqi, patient_count, hospital_equipment_data, hospital_staff_data
from agent import llm

# Initialize the string output parser
string_parser = StrOutputParser()

# Custom formatting parser for display
class FormattedOutputParser:
    """Custom parser to format LLM responses for console display"""
    
    def parse(self, text: str) -> str:
        """Parse and format text for better console display"""
        if not isinstance(text, str):
            text = str(text)
        
        # Remove or convert markdown formatting for console
        formatted_text = text
        
        # Convert **bold** to uppercase for console
        formatted_text = re.sub(r'\*\*(.*?)\*\*', r'\1', formatted_text)
        
        # Convert *italic* to regular text
        formatted_text = re.sub(r'\*(.*?)\*', r'\1', formatted_text)
        
        # Clean up extra whitespace
        formatted_text = re.sub(r'\n\s*\n', '\n\n', formatted_text)
        formatted_text = formatted_text.strip()
        
        return formatted_text

# Initialize the custom formatter
formatted_parser = FormattedOutputParser()

def search_duckduckgo(query: str, max_results: int = 3) -> list:
    """
    Simple DuckDuckGo search for hospital location and epidemic information
    """
    try:
        print(f"🔍 Searching: {query}")
        
        # Use DuckDuckGo instant answer API
        search_url = f"https://api.duckduckgo.com/?q={quote(query)}&format=json&no_html=1&skip_disambig=1"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            results = []
            
            # Get abstract (main answer)
            if data.get('Abstract'):
                results.append({
                    'title': data.get('AbstractSource', 'Search Result'),
                    'snippet': data.get('Abstract')
                })
            
            # Get related topics
            for topic in data.get('RelatedTopics', [])[:max_results-1]:
                if isinstance(topic, dict) and topic.get('Text'):
                    results.append({
                        'title': 'Related Information',
                        'snippet': topic.get('Text')
                    })
            
            # Get answer if available
            if data.get('Answer'):
                results.append({
                    'title': 'Direct Answer',
                    'snippet': data.get('Answer')
                })
            
            print(f"   Found {len(results)} results")
            return results[:max_results]
        
        print("   No API results, trying web search...")
        return fallback_search(query, max_results)
        
    except Exception as e:
        print(f"   Search error: {e}")
        return fallback_search(query, max_results)

def fallback_search(query: str, max_results: int = 3) -> list:
    """
    Fallback search method
    """
    try:
        # Simple web search fallback
        search_url = f"https://duckduckgo.com/?q={quote(query)}&format=json"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=5)
        
        # Return basic result indicating search was attempted
        return [{
            'title': 'Search Completed',
            'snippet': f'Search performed for: {query}. Please check manually for detailed information.'
        }]
        
    except Exception as e:
        return [{
            'title': 'Search Error',
            'snippet': f'Could not search for: {query}. Error: {str(e)}'
        }]

def verify_hospital_location(hospital_name: str) -> dict:
    """
    Extract location directly from user input - prioritize what user provides
    """
    try:
        hospital_lower = hospital_name.lower()
        
        # City mapping with coordinates
        city_coordinates = {
            "mumbai": {"lat": 19.0760, "lon": 72.8777, "display": "Mumbai, Maharashtra, India"},
            "delhi": {"lat": 28.6139, "lon": 77.2090, "display": "New Delhi, India"},
            "bangalore": {"lat": 12.9716, "lon": 77.5946, "display": "Bangalore, Karnataka, India"},
            "bengaluru": {"lat": 12.9716, "lon": 77.5946, "display": "Bangalore, Karnataka, India"},
            "chennai": {"lat": 13.0827, "lon": 80.2707, "display": "Chennai, Tamil Nadu, India"},
            "kolkata": {"lat": 22.5726, "lon": 88.3639, "display": "Kolkata, West Bengal, India"},
            "hyderabad": {"lat": 17.3850, "lon": 78.4867, "display": "Hyderabad, Telangana, India"},
            "pune": {"lat": 18.5204, "lon": 73.8567, "display": "Pune, Maharashtra, India"},
            "ahmedabad": {"lat": 23.0225, "lon": 72.5714, "display": "Ahmedabad, Gujarat, India"},
            "jaipur": {"lat": 26.9124, "lon": 75.7873, "display": "Jaipur, Rajasthan, India"},
            "lucknow": {"lat": 26.8467, "lon": 80.9462, "display": "Lucknow, Uttar Pradesh, India"},
            "chandigarh": {"lat": 30.7333, "lon": 76.7794, "display": "Chandigarh, India"},
            "gurgaon": {"lat": 28.4595, "lon": 77.0266, "display": "Gurgaon, Haryana, India"},
            "gurugram": {"lat": 28.4595, "lon": 77.0266, "display": "Gurugram, Haryana, India"},
            "noida": {"lat": 28.5355, "lon": 77.3910, "display": "Noida, Uttar Pradesh, India"},
            "rishikesh": {"lat": 30.0869, "lon": 78.2676, "display": "Rishikesh, Uttarakhand, India"},
            "jodhpur": {"lat": 26.2389, "lon": 73.0243, "display": "Jodhpur, Rajasthan, India"},
            "bhubaneswar": {"lat": 20.2961, "lon": 85.8245, "display": "Bhubaneswar, Odisha, India"},
            "vellore": {"lat": 12.9165, "lon": 79.1325, "display": "Vellore, Tamil Nadu, India"},
            "mangalore": {"lat": 12.9141, "lon": 74.8560, "display": "Mangalore, Karnataka, India"},
            "kochi": {"lat": 9.9312, "lon": 76.2673, "display": "Kochi, Kerala, India"},
            "coimbatore": {"lat": 11.0168, "lon": 76.9558, "display": "Coimbatore, Tamil Nadu, India"},
            "indore": {"lat": 22.7196, "lon": 75.8577, "display": "Indore, Madhya Pradesh, India"}
        }
        
        print(f"   Analyzing user input: '{hospital_name}'")
        
        # PRIORITY 1: Direct city detection from user input
        # Check each word in the input for city matches
        words = hospital_lower.split()
        for word in words:
            word = word.strip('.,!?;:')  # Remove punctuation
            if word in city_coordinates:
                coords = city_coordinates[word]
                print(f"   ✅ Found city '{word}' in user input!")
                return {
                    "city": word,
                    "display": coords["display"],
                    "lat": coords["lat"],
                    "lon": coords["lon"],
                    "found": True
                }
        
        # PRIORITY 2: Check for partial city matches in the full input
        for city, coords in city_coordinates.items():
            if city in hospital_lower:
                print(f"   ✅ Found city '{city}' in hospital name!")
                return {
                    "city": city,
                    "display": coords["display"],
                    "lat": coords["lat"],
                    "lon": coords["lon"],
                    "found": True
                }
        
        # PRIORITY 3: Ask LLM to extract location from user input directly
        print("   No direct city match, using LLM to analyze user input...")
        
        location_prompt = f"""
User Input: "{hospital_name}"

The user provided this hospital name with location. Extract the city from their input.

Look for any city names in: {hospital_name}

Available cities: mumbai, delhi, bangalore, bengaluru, chennai, kolkata, hyderabad, pune, ahmedabad, jaipur, lucknow, chandigarh, gurgaon, gurugram, noida, rishikesh, jodhpur, bhubaneswar, vellore, mangalore, kochi, coimbatore, indore

Respond with JSON:
{{
    "city": "city_name_lowercase",
    "display": "City, State, India",
    "lat": latitude_number,
    "lon": longitude_number,
    "found": true/false
}}

Examples:
- "Aims Delhi" → {{"city": "delhi", "display": "New Delhi, India", "lat": 28.6139, "lon": 77.2090, "found": true}}
- "Apollo Mumbai" → {{"city": "mumbai", "display": "Mumbai, Maharashtra, India", "lat": 19.0760, "lon": 72.8777, "found": true}}
- "Hospital in Bangalore" → {{"city": "bangalore", "display": "Bangalore, Karnataka, India", "lat": 12.9716, "lon": 77.5946, "found": true}}

If you can identify ANY city from the user input, set "found" to true.
Only use Delhi as default if absolutely no city can be identified.

Only respond with JSON, nothing else.
"""
        
        llm_chain = llm | string_parser
        location_response = llm_chain.invoke(location_prompt)
        
        # Parse JSON response
        import json
        try:
            location_data = json.loads(location_response.strip())
            detected_city = location_data.get("city", "").lower()
            
            # Validate the detected city exists in our coordinates
            if detected_city in city_coordinates:
                coords = city_coordinates[detected_city]
                print(f"   ✅ LLM detected city: '{detected_city}'")
                return {
                    "city": detected_city,
                    "display": coords["display"], 
                    "lat": coords["lat"],
                    "lon": coords["lon"],
                    "found": True
                }
            else:
                print(f"   ❌ LLM returned invalid city: '{detected_city}', using Delhi")
                return {
                    "city": "delhi",
                    "display": "New Delhi, India (default)",
                    "lat": 28.6139,
                    "lon": 77.2090,
                    "found": False
                }
        except Exception as json_error:
            print(f"   ❌ JSON parsing failed: {json_error}, using Delhi")
            return {
                "city": "delhi",
                "display": "New Delhi, India (default)",
                "lat": 28.6139,
                "lon": 77.2090,
                "found": False
            }
            
    except Exception as e:
        print(f"   ❌ Location extraction failed: {e}")
        return {
            "city": "delhi",
            "display": "New Delhi, India (default)",
            "lat": 28.6139,
            "lon": 77.2090,
            "found": False
        }

def search_recent_epidemics(location_name: str, city_name: str) -> dict:
    """
    Simple DuckDuckGo search for recent epidemics in the area
    """
    try:
        print(f"🦠 Searching for epidemics in {location_name}")
        
        # Simple epidemic search
        epidemic_query = f"{city_name} epidemic disease outbreak 2024 2025 dengue malaria health alert"
        search_results = search_duckduckgo(epidemic_query, max_results=3)
        
        # Combine search results
        epidemic_context = ""
        if search_results:
            for i, result in enumerate(search_results, 1):
                epidemic_context += f"{i}. {result['title']}: {result['snippet']}\n"
        
        # Analyze with LLM
        epidemic_prompt = f"""
Location: {location_name}
Search Results:
{epidemic_context}

Analyze for recent epidemics that could affect hospital patient surge.

Provide JSON response:
{{
    "epidemics_found": true/false,
    "impact": 0-100,
    "details": "description of health situation",
    "additional_patients": 0-50
}}

Look for:
- Dengue, Malaria, Chikungunya outbreaks
- COVID-19 surges
- Food poisoning incidents  
- Any infectious disease alerts

If no epidemics found, set epidemics_found to false, impact to 0.

Only respond with JSON, nothing else.
"""
        
        llm_chain = llm | string_parser
        epidemic_response = llm_chain.invoke(epidemic_prompt)
        
        # Parse JSON response
        import json
        try:
            epidemic_data = json.loads(epidemic_response.strip())
            impact = epidemic_data.get('impact', 0)
            print(f"   Epidemic Impact: {impact}/100")
            return epidemic_data
        except:
            return {
                "epidemics_found": False, 
                "impact": 0, 
                "details": f"No epidemic alerts found for {location_name}", 
                "additional_patients": 0
            }
            
    except Exception as e:
        print(f"   Epidemic search error: {e}")
        return {
            "epidemics_found": False, 
            "impact": 0, 
            "details": "Could not check epidemic status", 
            "additional_patients": 0
        }

def calculate_real_aqi(pm25_value):
    """
    Convert PM2.5 concentration to real AQI value (0-500 scale)
    Based on US EPA AQI calculation standards
    """
    # PM2.5 AQI breakpoints (concentration ranges and corresponding AQI ranges)
    pm25_breakpoints = [
        (0.0, 12.0, 0, 50),      # Good
        (12.1, 35.4, 51, 100),   # Moderate  
        (35.5, 55.4, 101, 150),  # Unhealthy for Sensitive Groups
        (55.5, 150.4, 151, 200), # Unhealthy
        (150.5, 250.4, 201, 300), # Very Unhealthy
        (250.5, 350.4, 301, 400), # Hazardous
        (350.5, 500.4, 401, 500)  # Hazardous+
    ]
    
    # Find the appropriate breakpoint
    for c_low, c_high, aqi_low, aqi_high in pm25_breakpoints:
        if c_low <= pm25_value <= c_high:
            # Linear interpolation formula
            aqi = ((aqi_high - aqi_low) / (c_high - c_low)) * (pm25_value - c_low) + aqi_low
            return int(round(aqi))
    
    # If value is beyond the highest breakpoint, return maximum AQI
    return 500


class GraphState(TypedDict):
    messages: Annotated[List, add_messages]
    hospital_name: str
    hospital_location: str
    coordinates: Dict[str, float]
    weather_data: Dict[str, Any]
    aqi_data: Dict[str, Any]
    predicted_patients: int
    epidemic_data: Dict[str, Any]
    hospital_equipment: List[Dict[str, Any]]
    hospital_staff: List[Dict[str, Any]]
    analysis: str
    analysis_complete: bool
    chat_context: str
    error: str


def get_hospital_name_node(state: GraphState) -> GraphState:
    """
    Node to get hospital name from user input
    """
    messages = state.get("messages", [])
    
    if not messages:
        # First interaction - ask for hospital name
        response = "Hello! I'm your Hospital Patient Count Prediction Agent. Please provide the name of the hospital you'd like to analyze."
        return {
            **state,
            "messages": [AIMessage(content=response)]
        }
    
    # Get the last user message
    last_message = messages[-1]
    if isinstance(last_message, HumanMessage):
        hospital_name = last_message.content.strip()
        if hospital_name:
            return {
                **state,
                "hospital_name": hospital_name,
                "messages": messages + [AIMessage(content=f"Got it! I'll analyze patient surge predictions for {hospital_name}. Let me fetch the location and environmental data...")]
            }
    
    return {
        **state,
        "error": "Please provide a valid hospital name"
    }


def get_location_node(state: GraphState) -> GraphState:
    """
    Node to get hospital location coordinates using a simple mapping or user input
    """
    hospital_name = state.get("hospital_name", "")
    
    if not hospital_name:
        return {
            **state,
            "error": "Hospital name not provided"
        }
    
    try:
        # Simple location mapping for common cities (you can expand this)
        city_coordinates = {
            "delhi": {"lat": 28.61394, "lon": 77.20902, "location": "New Delhi, India"},
            "mumbai": {"lat": 19.0760, "lon": 72.8777, "location": "Mumbai, Maharashtra, India"},
            "bangalore": {"lat": 12.9716, "lon": 77.5946, "location": "Bangalore, Karnataka, India"},
            "chennai": {"lat": 13.0827, "lon": 80.2707, "location": "Chennai, Tamil Nadu, India"},
            "kolkata": {"lat": 22.5726, "lon": 88.3639, "location": "Kolkata, West Bengal, India"},
            "pune": {"lat": 18.5204, "lon": 73.8567, "location": "Pune, Maharashtra, India"},
            "hyderabad": {"lat": 17.3850, "lon": 78.4867, "location": "Hyderabad, Telangana, India"},
            "ahmedabad": {"lat": 23.0225, "lon": 72.5714, "location": "Ahmedabad, Gujarat, India"}
        }
        
        # Try to match the hospital name with a city
        hospital_lower = hospital_name.lower()
        matched_city = None
        
        for city, coord_info in city_coordinates.items():
            if city in hospital_lower:
                matched_city = coord_info
                break
        
        if matched_city:
            return {
                **state,
                "coordinates": {"lat": matched_city["lat"], "lon": matched_city["lon"]},
                "hospital_location": matched_city["location"]
            }
        else:
            # Default to Delhi if no match found
            default_city = city_coordinates["delhi"]
            return {
                **state,
                "coordinates": {"lat": default_city["lat"], "lon": default_city["lon"]},
                "hospital_location": f"{hospital_name}, {default_city['location']} (using default location)"
            }
    
    except Exception as e:
        return {
            **state,
            "error": f"Error getting location: {str(e)}"
        }


def get_weather_node(state: GraphState) -> GraphState:
    """
    Node to fetch weather data for the hospital location
    """
    hospital_location = state.get("hospital_location", "")
    
    if not hospital_location:
        return {
            **state,
            "error": "Hospital location not available"
        }
    
    try:
        # Extract city name for weather API
        city_name = hospital_location.split(',')[0].strip()
        weather_data = weather(location=city_name)
        
        return {
            **state,
            "weather_data": weather_data
        }
    
    except Exception as e:
        return {
            **state,
            "error": f"Error fetching weather data: {str(e)}"
        }


def get_aqi_node(state: GraphState) -> GraphState:
    """
    Node to fetch air quality data for the hospital coordinates
    """
    coordinates = state.get("coordinates", {})
    
    if not coordinates:
        return {
            **state,
            "error": "Coordinates not available"
        }
    
    try:
        aqi_data = aqi(lat=coordinates["lat"], lon=coordinates["lon"])
        
        return {
            **state,
            "aqi_data": aqi_data
        }
    
    except Exception as e:
        return {
            **state,
            "error": f"Error fetching AQI data: {str(e)}"
        }


def predict_patients_node(state: GraphState) -> GraphState:
    """
    Node to predict patient count based on environmental data
    """
    weather_data = state.get("weather_data", {})
    aqi_data = state.get("aqi_data", {})
    
    if not weather_data or not aqi_data:
        return {
            **state,
            "error": "Weather or AQI data not available"
        }
    
    try:
        # Validate required data
        required_weather_keys = ["temp_max", "temp_min", "humidity"]
        required_aqi_keys = ["aqi", "pm2_5", "pm10"]
        
        for key in required_weather_keys:
            if key not in weather_data or weather_data[key] is None:
                return {
                    **state,
                    "error": f"Missing weather data: {key}"
                }
        
        for key in required_aqi_keys:
            if key not in aqi_data or aqi_data[key] is None:
                return {
                    **state,
                    "error": f"Missing AQI data: {key}"
                }
        
        # For now, assuming no festival (you can extend this to check for festivals)
        predicted_patients = patient_count(
            aqi=int(aqi_data["aqi"]),
            pm2_5=float(aqi_data["pm2_5"]),
            pm10=float(aqi_data["pm10"]),
            i_festival=False,  # You can add logic to detect festivals
            festival_name="None",
            temp_max=float(weather_data["temp_max"]),
            temp_min=float(weather_data["temp_min"]),
            humidity=float(weather_data["humidity"])
        )
        
        # Ensure we have a valid integer result
        if predicted_patients is None:
            predicted_patients = 0
        
        return {
            **state,
            "predicted_patients": int(predicted_patients)
        }
    
    except Exception as e:
        return {
            **state,
            "error": f"Error predicting patient count: {str(e)}"
        }


def analyze_surge_node(state: GraphState) -> GraphState:
    """
    Node to analyze hospital surge based on predicted patient count and environmental conditions
    """
    hospital_name = state.get("hospital_name", "")
    predicted_patients = state.get("predicted_patients", 0)
    weather_data = state.get("weather_data", {})
    aqi_data = state.get("aqi_data", {})
    
    # Create analysis prompt for the LLM
    analysis_prompt = f"""
    Based on the following data for {hospital_name}, analyze the potential hospital surge:

    Predicted Patient Count: {predicted_patients}

    Weather Conditions:
    - Temperature: {weather_data.get('temp_min', 'N/A')}°C to {weather_data.get('temp_max', 'N/A')}°C
    - Humidity: {weather_data.get('humidity', 'N/A')}%
    - Weather: {weather_data.get('weather', 'N/A')}
    - UV Index: {weather_data.get('uvindex', 'N/A')}
    - Wind Speed: {weather_data.get('windspeed', 'N/A')} mph
    - Visibility: {weather_data.get('visibility', 'N/A')} miles

    Air Quality:
    - AQI: {aqi_data.get('aqi', 'N/A')} (1=Good, 2=Fair, 3=Moderate, 4=Poor, 5=Very Poor)
    - PM2.5: {aqi_data.get('pm2_5', 'N/A')} μg/m³
    - PM10: {aqi_data.get('pm10', 'N/A')} μg/m³
    - NO2: {aqi_data.get('no2', 'N/A')} μg/m³
    - O3: {aqi_data.get('o3', 'N/A')} μg/m³

    Please provide:
    1. Surge level assessment (Low/Moderate/High)
    2. Key factors contributing to patient load
    3. Recommendations for hospital preparedness
    4. Focus areas (respiratory issues, heat-related conditions, etc.)

    Keep the analysis concise and actionable.
    """
    
    try:
        response = llm.invoke(analysis_prompt)
        analysis = response.content
        
        return {
            **state,
            "analysis": analysis
        }
    
    except Exception as e:
        return {
            **state,
            "error": f"Error analyzing surge: {str(e)}"
        }


def final_response_node(state: GraphState) -> GraphState:
    """
    Node to provide final response to the user
    """
    hospital_name = state.get("hospital_name", "")
    hospital_location = state.get("hospital_location", "")
    predicted_patients = state.get("predicted_patients", 0)
    analysis = state.get("analysis", "")
    error = state.get("error", "")
    
    if error:
        final_message = f"❌ Error occurred: {error}"
    else:
        final_message = f"""
📊 **Hospital Surge Analysis for {hospital_name}**

📍 **Location:** {hospital_location}

👥 **Predicted Patient Count:** {predicted_patients}

🔍 **Surge Analysis:**
{analysis}

---
Analysis complete! The hospital can use this information for staff scheduling and resource planning.
        """
    
    return {
        **state,
        "messages": state["messages"] + [AIMessage(content=final_message)]
    }


def should_continue(state: GraphState) -> str:
    """
    Conditional edge to determine next step based on current state
    """
    if state.get("error"):
        return "final_response"
    
    if not state.get("hospital_name"):
        return "get_hospital_name"
    
    if not state.get("coordinates"):
        return "get_location"
    
    if not state.get("weather_data"):
        return "get_weather"
    
    if not state.get("aqi_data"):
        return "get_aqi"
    
    if not state.get("predicted_patients"):
        return "predict_patients"
    
    if not state.get("analysis"):
        return "analyze_surge"
    
    return "final_response"


def is_hospital_related_query(user_input: str) -> bool:
    """
    Use LLM to intelligently determine if query is for hospital analysis
    """
    try:
        validation_prompt = f"""
You are a hospital name validation assistant. Determine if this user input is a hospital name or request for hospital analysis.

User Input: "{user_input}"

Analyze if this is:
- A hospital name (e.g., "AIIMS Delhi", "Apollo Mumbai", "Fortis Bangalore")
- A request for hospital analysis (e.g., "analyze hospital surge", "check hospital capacity")
- A hospital with location (e.g., "Aims Delhi", "Max Hospital Gurgaon")
- Medical facility name (clinic, medical center, health center)

REJECT if it's clearly:
- Programming requests ("write python code", "debug function")  
- General questions ("what is weather", "how to calculate")
- Non-medical topics ("movie recommendations", "cooking recipe")
- Technical queries ("machine learning model", "data analysis")

Be flexible with hospital name variations and typos (e.g., "Aims" instead of "AIIMS").

Respond with ONLY: "HOSPITAL" or "NOT_HOSPITAL"

Examples:
"AIIMS Delhi" → HOSPITAL
"Aims Delhi" → HOSPITAL (typo tolerance)
"Apollo Mumbai hospital" → HOSPITAL
"write python code" → NOT_HOSPITAL
"what is machine learning" → NOT_HOSPITAL
"Max hospital in Gurgaon" → HOSPITAL
"""

        llm_chain = llm | string_parser
        llm_response = llm_chain.invoke(validation_prompt).strip().upper()
        
        # Parse LLM response
        if "HOSPITAL" in llm_response and "NOT_HOSPITAL" not in llm_response:
            return True
        elif "NOT_HOSPITAL" in llm_response:
            return False
        else:
            # If LLM response is unclear, fall back to basic check
            return is_basic_hospital_name_check(user_input)
            
    except Exception as e:
        print(f"   LLM validation error: {e}, using fallback...")
        # Fallback to basic validation if LLM fails
        return is_basic_hospital_name_check(user_input)

def is_basic_hospital_name_check(user_input: str) -> bool:
    """
    Fallback basic check for hospital names
    """
    user_lower = user_input.lower().strip()
    
    # Obvious non-hospital keywords
    reject_keywords = [
        'python', 'code', 'programming', 'function', 'debug', 'script',
        'what is', 'how to', 'explain programming', 'machine learning'
    ]
    
    if any(keyword in user_lower for keyword in reject_keywords):
        return False
    
    # Hospital indicators
    hospital_keywords = [
        'hospital', 'aiims', 'apollo', 'fortis', 'max', 'clinic', 'medical'
    ]
    
    if any(keyword in user_lower for keyword in hospital_keywords):
        return True
    
    # City names (likely hospital + city format)
    city_names = [
        'mumbai', 'delhi', 'bangalore', 'chennai', 'kolkata', 'hyderabad'
    ]
    
    words = user_lower.split()
    for word in words:
        if word in city_names:
            return True
    
    # Accept short inputs that could be hospital names
    if len(words) <= 3:
        return True
    
    return False

def is_hospital_management_query(user_input: str) -> bool:
    """
    Use LLM to intelligently determine if query is hospital management related
    """
    try:
        validation_prompt = f"""
You are a hospital management validation assistant. Determine if this user query is related to hospital management, operations, or healthcare administration.

User Query: "{user_input}"

Analyze if this query is about:
- Hospital operations, staffing, equipment, resources
- Patient management, surge planning, capacity
- Medical procedures, treatments, departments  
- Healthcare administration, budgets, protocols
- Emergency preparedness, safety, compliance
- Questions about hospital analysis results
- Clarifications about medical recommendations

REJECT queries about:
- Programming, coding, software development
- General knowledge (weather, sports, entertainment)
- Non-medical topics (cooking, movies, politics)
- Personal life advice not related to hospital work
- Academic subjects unrelated to healthcare
- Or any other unrelated topics that are not mentioned above

Respond with ONLY: "HOSPITAL" or "NOT_HOSPITAL"

Examples:
"How should we manage ICU capacity?" → HOSPITAL
"What staffing do we need for respiratory cases?" → HOSPITAL  
"Explain the surge prediction factors" → HOSPITAL
"Write Python code for data analysis" → NOT_HOSPITAL
"What's the weather like today?" → NOT_HOSPITAL
"Tell me a joke" → NOT_HOSPITAL
"""

        llm_chain = llm | string_parser
        llm_response = llm_chain.invoke(validation_prompt).strip().upper()
        
        # Parse LLM response
        if "HOSPITAL" in llm_response and "NOT_HOSPITAL" not in llm_response:
            return True
        elif "NOT_HOSPITAL" in llm_response:
            return False
        else:
            # If LLM response is unclear, fall back to basic keyword check
            return is_basic_hospital_check(user_input)
            
    except Exception as e:
        print(f"   LLM validation error: {e}, using fallback...")
        # Fallback to basic keyword validation if LLM fails
        return is_basic_hospital_check(user_input)

def is_basic_hospital_check(user_input: str) -> bool:
    """
    Fallback basic keyword check for hospital queries
    """
    user_lower = user_input.lower().strip()
    
    # Obvious non-hospital keywords
    reject_keywords = [
        'python', 'code', 'programming', 'script', 'algorithm', 'function',
        'weather today', 'movie', 'recipe', 'sports', 'politics', 'cryptocurrency'
    ]
    
    if any(keyword in user_lower for keyword in reject_keywords):
        return False
    
    # Basic hospital keywords
    hospital_keywords = [
        'staff', 'doctor', 'nurse', 'patient', 'hospital', 'medical', 'treatment',
        'equipment', 'bed', 'surge', 'capacity', 'management', 'why', 'how', 'what'
    ]
    
    if any(keyword in user_lower for keyword in hospital_keywords):
        return True
    
    # For ambiguous short queries, accept (LLM should handle these)
    return len(user_input.split()) <= 5

def extract_city_from_hospital_name(hospital_name: str) -> dict:
    """
    Extract city directly from hospital name using pattern matching
    """
    hospital_lower = hospital_name.lower()
    
    # Comprehensive city mapping
    city_coordinates = {
        "mumbai": {"lat": 19.0760, "lon": 72.8777, "display": "Mumbai, Maharashtra, India"},
        "delhi": {"lat": 28.6139, "lon": 77.2090, "display": "New Delhi, India"},
        "bangalore": {"lat": 12.9716, "lon": 77.5946, "display": "Bangalore, Karnataka, India"},
        "bengaluru": {"lat": 12.9716, "lon": 77.5946, "display": "Bangalore, Karnataka, India"},
        "chennai": {"lat": 13.0827, "lon": 80.2707, "display": "Chennai, Tamil Nadu, India"},
        "kolkata": {"lat": 22.5726, "lon": 88.3639, "display": "Kolkata, West Bengal, India"},
        "hyderabad": {"lat": 17.3850, "lon": 78.4867, "display": "Hyderabad, Telangana, India"},
        "pune": {"lat": 18.5204, "lon": 73.8567, "display": "Pune, Maharashtra, India"},
        "ahmedabad": {"lat": 23.0225, "lon": 72.5714, "display": "Ahmedabad, Gujarat, India"},
        "jaipur": {"lat": 26.9124, "lon": 75.7873, "display": "Jaipur, Rajasthan, India"},
        "lucknow": {"lat": 26.8467, "lon": 80.9462, "display": "Lucknow, Uttar Pradesh, India"},
        "chandigarh": {"lat": 30.7333, "lon": 76.7794, "display": "Chandigarh, India"},
        "gurgaon": {"lat": 28.4595, "lon": 77.0266, "display": "Gurgaon, Haryana, India"},
        "gurugram": {"lat": 28.4595, "lon": 77.0266, "display": "Gurugram, Haryana, India"},
        "noida": {"lat": 28.5355, "lon": 77.3910, "display": "Noida, Uttar Pradesh, India"},
        "rishikesh": {"lat": 30.0869, "lon": 78.2676, "display": "Rishikesh, Uttarakhand, India"},
        "jodhpur": {"lat": 26.2389, "lon": 73.0243, "display": "Jodhpur, Rajasthan, India"},
        "bhubaneswar": {"lat": 20.2961, "lon": 85.8245, "display": "Bhubaneswar, Odisha, India"},
        "vellore": {"lat": 12.9165, "lon": 79.1325, "display": "Vellore, Tamil Nadu, India"},
        "mangalore": {"lat": 12.9141, "lon": 74.8560, "display": "Mangalore, Karnataka, India"},
        "kochi": {"lat": 9.9312, "lon": 76.2673, "display": "Kochi, Kerala, India"},
        "coimbatore": {"lat": 11.0168, "lon": 76.9558, "display": "Coimbatore, Tamil Nadu, India"},
        "indore": {"lat": 22.7196, "lon": 75.8577, "display": "Indore, Madhya Pradesh, India"}
    }
    
    # Check for direct city matches (prioritize longer matches first)
    sorted_cities = sorted(city_coordinates.keys(), key=len, reverse=True)
    
    for city in sorted_cities:
        if city in hospital_lower:
            coords = city_coordinates[city]
            return {
                "city": city,
                "display": coords["display"],
                "lat": coords["lat"],
                "lon": coords["lon"],
                "found": True
            }
    
    # No city found, return None to indicate we should try other methods
    return None

def extract_location_with_llm(hospital_name: str) -> dict:
    """
    Use LLM to extract location information from hospital name - only as backup
    """
    try:
        # First try direct city extraction
        direct_result = extract_city_from_hospital_name(hospital_name)
        if direct_result:
            return direct_result
        
        # If no direct match, use LLM as backup
        location_prompt = f"""
Hospital Name: "{hospital_name}"

Extract the city from this hospital name. Look for city names mentioned in the hospital name.

Common Indian cities: mumbai, delhi, bangalore, chennai, kolkata, hyderabad, pune, ahmedabad, jaipur, lucknow, chandigarh, gurgaon, gurugram, noida, rishikesh, jodhpur, bhubaneswar, vellore, mangalore, kochi, coimbatore, indore

Respond with JSON:
{{
    "city": "city_name_lowercase",
    "display": "City, State, India", 
    "lat": latitude_number,
    "lon": longitude_number,
    "found": true/false
}}

If you can identify a city from the hospital name, set "found" to true.
Otherwise set "found" to false and use Delhi.

Only respond with JSON, nothing else.
"""
        
        llm_chain = llm | string_parser
        location_response = llm_chain.invoke(location_prompt)
        
        # Try to parse the JSON response
        import json
        try:
            location_data = json.loads(location_response.strip())
            return location_data
        except:
            # Fallback if JSON parsing fails
            return {
                "city": "delhi",
                "display": "New Delhi, India (default)",
                "lat": 28.6139,
                "lon": 77.2090,
                "found": False
            }
    except:
        # Fallback if LLM fails
        return {
            "city": "delhi", 
            "display": "New Delhi, India (default)",
            "lat": 28.6139,
            "lon": 77.2090,
            "found": False
        }

def handle_management_chat(state: GraphState) -> GraphState:
    """
    Handle follow-up chat about hospital management after initial analysis
    """
    messages = state.get("messages", [])
    hospital_name = state.get("hospital_name", "")
    predicted_patients = state.get("predicted_patients", 0)
    analysis = state.get("analysis", "")
    chat_context = state.get("chat_context", "")
    
    # Get the last user message
    last_message = messages[-1] if messages else None
    if not isinstance(last_message, HumanMessage):
        return {
            **state,
            "error": "Expected user input for chat"
        }
    
    user_input = last_message.content.strip()
    
    # Validate if it's a hospital management query
    if not is_hospital_management_query(user_input):
        rejection_msg = "I can only help with hospital management and operations questions related to your analysis. Please ask about staffing, equipment, patient management, resource allocation, or other hospital operational topics."
        return {
            **state,
            "messages": messages + [AIMessage(content=rejection_msg)]
        }
    
    # Check if user is asking for specific doctor/staff information
    staff_keywords = ['doctor', 'physician', 'staff', 'nurse', 'specialist', 'pulmonologist', 'cardiologist', 'contact', 'call', 'EMT', 'emergency']
    equipment_keywords = ['equipment', 'ventilator', 'oxygen', 'bed', 'machine', 'device', 'supply', 'nebulizer', 'defibrillator']
    
    needs_staff_data = any(keyword.lower() in user_input.lower() for keyword in staff_keywords)
    needs_equipment_data = any(keyword.lower() in user_input.lower() for keyword in equipment_keywords)
    
    # Fetch real hospital data if needed
    staff_data_str = ""
    equipment_data_str = ""
    
    if needs_staff_data:
        print("🏥 Fetching current staff data...")
        try:
            staff_data = hospital_staff_data()
            # Format staff data for LLM context
            staff_summary = []
            doctors = [staff for staff in staff_data if 'Doctor' in staff['position'] or 'MD' in staff['qualification'] or 'MBBS' in staff['qualification']]
            available_doctors = [staff for staff in doctors if staff['availability'] == 'Yes']
            
            for i, staff in enumerate(available_doctors[:15]):  # Show first 15 available doctors
                specialization = staff['qualification'].replace('"', '').replace('MBBS, ', '').replace('MD (', '').replace(')', '')
                staff_summary.append(f"• Dr. {staff['name']} - {staff['position']} - Specialization: {specialization} - Available: {staff['availability']} - Shift: {staff['working_time']}")
            
            staff_data_str = f"\n\nAVAILABLE DOCTORS ({len(available_doctors)} total, showing first {min(15, len(available_doctors))}):\n" + "\n".join(staff_summary)
            
            if len(available_doctors) > 15:
                staff_data_str += f"\n... and {len(available_doctors) - 15} more available doctors"
                
            # Also show emergency/critical care staff
            emergency_staff = [staff for staff in staff_data if any(keyword in staff['position'].lower() for keyword in ['emergency', 'emt', 'paramedic', 'critical']) and staff['availability'] == 'Yes']
            if emergency_staff:
                emergency_summary = []
                for staff in emergency_staff[:10]:
                    emergency_summary.append(f"• {staff['name']} - {staff['position']} - {staff['qualification']} - Shift: {staff['working_time']}")
                staff_data_str += f"\n\nEMERGENCY STAFF AVAILABLE ({len(emergency_staff)} total):\n" + "\n".join(emergency_summary)
                
        except Exception as e:
            staff_data_str = f"\n\nSTAFF DATA ERROR: {str(e)}"
    
    if needs_equipment_data:
        print("🏥 Fetching current equipment data...")
        try:
            equipment_data = hospital_equipment_data()
            # Format equipment data for LLM context
            equipment_summary = []
            
            # Filter for critical equipment for EMT/emergency situations
            critical_equipment = [eq for eq in equipment_data if any(keyword in eq['equipment'].lower() for keyword in ['defibrillator', 'ventilator', 'oxygen', 'ecg', 'monitor', 'iv', 'pulse'])]
            
            for i, eq in enumerate(critical_equipment[:15]):  # Show first 15 critical equipment items
                availability_status = "Available" if eq['current_capacity'] > 0 else "Out of Stock"
                utilization = f"{eq['current_capacity']}/{eq['max_capacity']}"
                equipment_summary.append(f"• {eq['equipment']} - Capacity: {utilization} - Status: {availability_status}")
                
            equipment_data_str = f"\n\nCRITICAL EQUIPMENT INVENTORY ({len(critical_equipment)} items, showing first {min(15, len(critical_equipment))}):\n" + "\n".join(equipment_summary)
            
            # Show all equipment if requested
            if 'all equipment' in user_input.lower() or 'complete inventory' in user_input.lower():
                all_equipment = []
                for eq in equipment_data[:20]:  # Show first 20 items of all equipment
                    availability_status = "Available" if eq['current_capacity'] > 0 else "Out of Stock"
                    utilization = f"{eq['current_capacity']}/{eq['max_capacity']}"
                    all_equipment.append(f"• {eq['equipment']} - Capacity: {utilization} - Status: {availability_status}")
                equipment_data_str += f"\n\nALL EQUIPMENT ({len(equipment_data)} total items, showing first 20):\n" + "\n".join(all_equipment)
                
        except Exception as e:
            equipment_data_str = f"\n\nEQUIPMENT DATA ERROR: {str(e)}"
    
    # Build context for the chat
    context_summary = f"""
HOSPITAL: {hospital_name}
CURRENT ANALYSIS CONTEXT:
- Predicted Patient Count: {predicted_patients}
- Previous Analysis: {analysis[:500]}...
- Chat History: {chat_context}
{staff_data_str}
{equipment_data_str}
"""
    
    # Generate management advice
    management_prompt = f"""
You are a hospital management consultant. Based on the previous surge analysis and real hospital data, provide specific advice for this management question.

CONTEXT:
{context_summary}

USER QUESTION: "{user_input}"

IMPORTANT INSTRUCTIONS:
- If the user asks for specific doctors/staff to contact, provide ACTUAL names and contact details from the staff data above
- If the user asks about equipment, provide ACTUAL equipment names, locations, and availability from the equipment data above  
- If asking about EMT/emergency situations, recommend specific emergency medicine doctors and cardiologists by name
- Be specific and actionable using the real data provided
- For additional patients with specific conditions, recommend doctors with relevant specializations

Provide practical, actionable advice for hospital management using the actual hospital data.
"""
    
    try:
        llm_chain = llm | string_parser
        management_response = llm_chain.invoke(management_prompt)
        
        # Parse the response through string parser for consistent formatting
        parsed_response = string_parser.parse(management_response)
        
        # Update chat context for memory
        updated_context = f"{chat_context}\nQ: {user_input}\nA: {parsed_response[:200]}..."
        
        return {
            **state,
            "chat_context": updated_context,
            "messages": messages + [AIMessage(content=parsed_response)]
        }
        
    except Exception as e:
        error_msg = f"Error generating management advice: {str(e)}"
        return {
            **state,
            "error": error_msg,
            "messages": messages + [AIMessage(content=error_msg)]
        }

def process_hospital_workflow(state: GraphState) -> GraphState:
    """
    Single comprehensive node that handles initial analysis and follow-up chat
    """
    messages = state.get("messages", [])
    analysis_complete = state.get("analysis_complete", False)
    
    # If analysis is complete, handle management chat
    if analysis_complete and messages:
        return handle_management_chat(state)
    
    # Check if we need to ask for hospital name
    if not messages:
        greeting_msg_raw = "Hello! I'm your Hospital Patient Count Prediction Agent. I analyze patient surge predictions for hospitals based on environmental factors. Please provide the name of the hospital you'd like to analyze (e.g., 'AIIMS Delhi', 'Apollo Mumbai', 'Fortis Bangalore'):"
        # Parse greeting through both parsers for consistent formatting
        greeting_parsed = string_parser.parse(greeting_msg_raw)
        greeting_msg = formatted_parser.parse(greeting_parsed)
        return {
            **state,
            "messages": [AIMessage(content=str(greeting_msg))]
        }
    
    # Get the last user message
    last_message = messages[-1]
    if not isinstance(last_message, HumanMessage):
        return {
            **state,
            "error": "Expected user input"
        }
    
    user_input = last_message.content.strip()
    if not user_input:
        error_msg_raw = "Please provide a valid hospital name."
        # Parse error message through both parsers
        error_parsed = string_parser.parse(error_msg_raw)
        error_msg = formatted_parser.parse(error_parsed)
        return {
            **state,
            "messages": messages + [AIMessage(content=str(error_msg))],
            "error": "No hospital name provided"
        }
    
    # Check if the query is hospital-related
    if not is_hospital_related_query(user_input):
        rejection_msg_raw = "I'm sorry, I can only help with hospital patient surge analysis. Please provide a hospital name for analysis (e.g., 'AIIMS Delhi', 'Apollo Mumbai'). For other queries, please use a different assistant."
        rejection_parsed = string_parser.parse(rejection_msg_raw)
        rejection_msg = formatted_parser.parse(rejection_parsed)
        return {
            **state,
            "messages": messages + [AIMessage(content=str(rejection_msg))],
            "error": "Non-hospital query"
        }
    
    hospital_name = user_input
    
    try:
        # Step 1: Get location using DuckDuckGo search + LLM
        print(f"\n📍 Analyzing hospital: {hospital_name}")
        print("🔍 Using DuckDuckGo search to verify location...")
        
        # Use DuckDuckGo search to verify location information
        location_data_raw = verify_hospital_location(hospital_name)
        
        # Process location data through string parsing
        location_data = {
            "city_name": str(location_data_raw.get("city", "delhi")),
            "display": str(location_data_raw.get("display", "Unknown Location")),
            "lat": float(str(location_data_raw.get("lat", 28.6139))),
            "lon": float(str(location_data_raw.get("lon", 77.2090))),
            "found": bool(location_data_raw.get("found", False))
        }
        
        print(f"📊 LLM Location Detection:")
        print(f"   Hospital Input: {hospital_name}")
        print(f"   Location Found by LLM: {'Yes' if location_data['found'] else 'No (using default)'}")
        print(f"   Detected City: {location_data['city_name'].title()}")
        print(f"   Coordinates: {location_data['lat']}, {location_data['lon']}")
        print(f"   Full Location: {location_data['display']}")
        
        # Step 2: Get weather data
        print("\n🌤️ Fetching weather data...")
        weather_raw = weather(location=location_data['city_name'])
        
        # Print raw weather API response
        print("📊 Weather API Response:")
        for key, value in weather_raw.items():
            print(f"   {key}: {value}")
        
        # Parse weather data through string conversion
        weather_data = {}
        for key, value in weather_raw.items():
            if value is not None:
                weather_data[key] = str(value) if isinstance(value, (int, float)) else value
            else:
                weather_data[key] = "0"
        
        # Convert numeric fields back to float for calculations
        weather_data['temp_max'] = float(weather_data.get('temp_max', 25))
        weather_data['temp_min'] = float(weather_data.get('temp_min', 15))
        weather_data['humidity'] = float(weather_data.get('humidity', 50))
        
        print("✅ Processed Weather Data:")
        print(f"   Temperature Range: {weather_data['temp_min']}°C to {weather_data['temp_max']}°C")
        print(f"   Humidity: {weather_data['humidity']}%")
        print(f"   Weather Condition: {weather_data.get('weather', 'Unknown')}")
        
        # Step 3: Get AQI data
        print("\n🌬️ Fetching air quality data...")
        aqi_raw = aqi(lat=location_data["lat"], lon=location_data["lon"])
        
        # Print raw AQI API response
        print("📊 AQI API Response:")
        for key, value in aqi_raw.items():
            print(f"   {key}: {value}")
        
        # Parse AQI data through string conversion
        aqi_data = {}
        for key, value in aqi_raw.items():
            if value is not None:
                aqi_data[key] = str(value) if isinstance(value, (int, float)) else value
            else:
                aqi_data[key] = "0"
        
        # Convert numeric fields back to appropriate types for calculations
        aqi_data['aqi'] = int(float(aqi_data.get('aqi', 1)))
        aqi_data['pm2_5'] = float(aqi_data.get('pm2_5', 25))
        aqi_data['pm10'] = float(aqi_data.get('pm10', 50))
        
        print("✅ Processed AQI Data:")
        print(f"   AQI Level: {aqi_data['aqi']} (1=Good, 2=Fair, 3=Moderate, 4=Poor, 5=Very Poor)")
        print(f"   PM2.5: {aqi_data['pm2_5']} μg/m³")
        print(f"   PM10: {aqi_data['pm10']} μg/m³")
        print(f"   NO2: {aqi_data.get('no2', 'N/A')} μg/m³")
        print(f"   O3: {aqi_data.get('o3', 'N/A')} μg/m³")
        
        # Step 4: Predict patients using ML model with robust fallback
        print("\n👥 Predicting patient count...")
        try:
            from patient_count_model.patient_predictor import predict_patient_count
            
            # Parse and validate all inputs through string conversion first
            aqi_str = str(aqi_data["aqi"])
            pm25_str = str(aqi_data["pm2_5"])
            pm10_str = str(aqi_data["pm10"])
            temp_max_str = str(weather_data["temp_max"])
            temp_min_str = str(weather_data["temp_min"])
            humidity_str = str(weather_data["humidity"])
            
            # Convert back to numbers after string parsing
            api_aqi_val = int(float(aqi_str))  # This is the 1-5 scale from API
            pm25_val = float(pm25_str)
            pm10_val = float(pm10_str)
            temp_max_val = float(temp_max_str)
            temp_min_val = float(temp_min_str)
            humidity_val = float(humidity_str)
            
            # Calculate REAL AQI from PM2.5 (0-500 scale) for ML model
            real_aqi_val = calculate_real_aqi(pm25_val)
            real_aqi_str = str(real_aqi_val)
            real_aqi_final = int(float(real_aqi_str))
            
            # Calculate pollution index using REAL AQI through string parsing
            pollution_index_calc = (real_aqi_final + pm25_val + pm10_val) / 3
            pollution_index_str = str(pollution_index_calc)
            pollution_index_val = float(pollution_index_str)
            
            # Calculate average temperature through string parsing
            temp_avg_calc = (temp_max_val + temp_min_val) / 2
            temp_avg_str = str(temp_avg_calc)
            temp_avg_val = float(temp_avg_str)
            
            # Print ML model input values
            print("📊 ML Model Input Values:")
            print(f"   API AQI (1-5 scale): {api_aqi_val}")
            print(f"   REAL AQI (0-500 scale): {real_aqi_final} [Calculated from PM2.5]")
            print(f"   PM2.5: {pm25_val} μg/m³")
            print(f"   PM10: {pm10_val} μg/m³")
            print(f"   Pollution Index: {pollution_index_val:.2f}")
            print(f"   Average Temperature: {temp_avg_val:.1f}°C")
            print(f"   Humidity: {humidity_val}%")
            print(f"   Is Festival: False")
            
            # Try ML prediction with REAL AQI values (0-500 scale)
            ml_result = predict_patient_count(
                AQI=real_aqi_final,  # Use real AQI, not API's 1-5 scale
                pm2_5=pm25_val,
                pm10=pm10_val,
                pollution_index=pollution_index_val,
                is_festival=False,
                festival_name=None,
                temperature=temp_avg_val,
                humidity=humidity_val
            )
            
            # Print ML model raw output
            print("📊 ML Model Raw Output:")
            for key, value in ml_result.items():
                print(f"   {key}: {value}")
            
            # Parse ML result through string conversion
            ml_status = str(ml_result.get('status', 'unknown'))
            ml_prediction = ml_result.get('predicted_patient_count')
            
            # Check if ML model worked and parse the result
            if ml_status == 'success' and ml_prediction is not None:
                prediction_str = str(ml_prediction)
                predicted_patients = int(float(prediction_str))
                print(f"✅ ML Model Success: Predicted {predicted_patients} patients")
            else:
                error_str = str(ml_result.get('error', 'Unknown ML error'))
                raise Exception(f"ML model returned: status={ml_status}, error={error_str}")
                
        except Exception as ml_error:
            # ML model failed, use intelligent fallback calculation
            error_str = str(ml_error)
            print(f"❌ ML model unavailable ({error_str})")
            print("🔄 Using fallback calculation...")
            
            # Parse all values through string conversion for fallback calculation
            aqi_str = str(aqi_data["aqi"])
            pm25_str = str(aqi_data["pm2_5"])
            pm10_str = str(aqi_data["pm10"])
            temp_max_str = str(weather_data["temp_max"])
            temp_min_str = str(weather_data["temp_min"])
            humidity_str = str(weather_data["humidity"])
            
            # Convert to numbers after string parsing
            api_aqi_val = int(float(aqi_str))  # API's 1-5 scale
            pm25_val = float(pm25_str)
            pm10_val = float(pm10_str)
            temp_max_val = float(temp_max_str)
            temp_min_val = float(temp_min_str)
            humidity_val = float(humidity_str)
            
            # Calculate real AQI for fallback calculation too
            real_aqi_val = calculate_real_aqi(pm25_val)
            
            # Calculate temperature average through string parsing
            temp_avg_calc = (temp_max_val + temp_min_val) / 2
            temp_avg_str = str(temp_avg_calc)
            temp_avg = float(temp_avg_str)
            
            # Base hospital load (typical daily patients)
            base_load_str = str(80)
            base_load = int(base_load_str)
            
            # AQI impact calculation using REAL AQI values (0-500 scale)
            aqi_impact_str = "0"
            if real_aqi_val <= 50:      # Good (0-50)
                aqi_impact_str = "0"
            elif real_aqi_val <= 100:   # Moderate (51-100)
                aqi_impact_str = "15"
            elif real_aqi_val <= 150:   # Unhealthy for Sensitive (101-150)
                aqi_impact_str = "30"
            elif real_aqi_val <= 200:   # Unhealthy (151-200)
                aqi_impact_str = "50"
            elif real_aqi_val <= 300:   # Very Unhealthy (201-300)
                aqi_impact_str = "75"
            else:                       # Hazardous (301+)
                aqi_impact_str = "100"
            
            aqi_impact = int(aqi_impact_str)
            
            # PM2.5 impact calculation through string parsing
            pm25_threshold_str = str(25)
            pm25_threshold = float(pm25_threshold_str)
            pm25_factor_str = str(0.8)
            pm25_factor = float(pm25_factor_str)
            
            pm25_impact_calc = max(0, (pm25_val - pm25_threshold) * pm25_factor)
            pm25_impact_str = str(pm25_impact_calc)
            pm25_impact = float(pm25_impact_str)
            
            # Temperature impact through string parsing
            temp_impact_str = "0"
            if temp_avg < 10 or temp_avg > 35:  # Extreme temperatures
                temp_impact_str = "15"
            elif temp_avg < 15 or temp_avg > 30:  # Moderately uncomfortable
                temp_impact_str = "8"
            
            temp_impact = int(temp_impact_str)
            
            # Humidity impact through string parsing
            humidity_impact_str = "0"
            if humidity_val < 30 or humidity_val > 80:
                humidity_impact_str = "5"
            
            humidity_impact = int(humidity_impact_str)
            
            # Print fallback calculation breakdown
            print("📊 Fallback Calculation Breakdown:")
            print(f"   Base Load: {base_load} patients")
            print(f"   Real AQI Impact ({real_aqi_val}): +{aqi_impact} patients")
            print(f"   PM2.5 Impact ({pm25_val} μg/m³): +{pm25_impact:.1f} patients")
            print(f"   Temperature Impact ({temp_avg:.1f}°C): +{temp_impact} patients")
            print(f"   Humidity Impact ({humidity_val}%): +{humidity_impact} patients")
            
            # Final calculation through string parsing
            total_calc = base_load + aqi_impact + pm25_impact + temp_impact + humidity_impact
            total_str = str(total_calc)
            predicted_patients = int(float(total_str))
            
            print(f"✅ Fallback Prediction: {predicted_patients} patients")
        
        # Step 4.5: Check for recent epidemics and adjust prediction
        print(f"\n🦠 Checking for recent epidemics...")
        epidemic_data = search_recent_epidemics(location_data['display'], location_data['city_name'])
        
        # Parse epidemic data through string conversion
        epidemics_found = bool(epidemic_data.get('epidemics_found', False))
        epidemic_impact = int(str(epidemic_data.get('impact', 0)))
        epidemic_details = str(epidemic_data.get('details', 'No epidemics detected'))
        additional_patients = int(str(epidemic_data.get('additional_patients', 0)))
        
        print(f"📊 Epidemic Analysis:")
        print(f"   Epidemics Found: {'Yes' if epidemics_found else 'No'}")
        print(f"   Impact Severity: {epidemic_impact}/100")
        print(f"   Additional Patients: +{additional_patients}")
        print(f"   Details: {epidemic_details}")
        
        # Adjust prediction based on epidemics
        original_prediction = predicted_patients
        if epidemics_found and additional_patients > 0:
            predicted_patients += additional_patients
            print(f"🔄 Adjusted Prediction: {original_prediction} + {additional_patients} = {predicted_patients} patients")
        
        # Step 5: Get hospital equipment and staff data
        print(f"\n🏥 Fetching hospital equipment and staff data...")
        
        try:
            equipment_data = hospital_equipment_data()
            staff_data = hospital_staff_data()
            
            print(f"📊 Hospital Data Retrieved:")
            print(f"   Equipment Items: {len(equipment_data)}")
            print(f"   Staff Members: {len(staff_data)}")
            
            # Parse equipment data through string conversion
            equipment_str = ""
            for item in equipment_data[:10]:  # Limit to first 10 for display
                equipment_str += f"- {item.get('equipment_name', 'Unknown')}: {item.get('quantity_available', 0)} available\n"
            
            # Parse staff data through string conversion  
            staff_str = ""
            staff_by_role = {}
            for member in staff_data:
                role = str(member.get('role', 'Unknown'))
                if role not in staff_by_role:
                    staff_by_role[role] = 0
                staff_by_role[role] += 1
            
            for role, count in staff_by_role.items():
                staff_str += f"- {role}: {count} staff members\n"
                
        except Exception as e:
            print(f"   ❌ Could not fetch hospital data: {e}")
            equipment_data = []
            staff_data = []
            equipment_str = "Equipment data unavailable"
            staff_str = "Staff data unavailable"

        # Step 6: Generate analysis with string-parsed values
        # Parse all display values through string conversion
        hospital_name_str = str(hospital_name)
        predicted_patients_str = str(predicted_patients)
        temp_min_str = str(weather_data['temp_min'])
        temp_max_str = str(weather_data['temp_max'])
        humidity_str = str(weather_data['humidity'])
        weather_desc_str = str(weather_data.get('weather', 'Unknown'))
        real_aqi_str = str(real_aqi_final)
        pm25_str = str(aqi_data['pm2_5'])
        pm10_str = str(aqi_data['pm10'])
        location_str = str(location_data['display'])
        
        print(f"\n🔍 Generating comprehensive surge analysis with hospital data...")
        
        # Parse epidemic data for analysis
        epidemics_found_str = str(epidemics_found)
        epidemic_impact_str = str(epidemic_impact)
        epidemic_details_str = str(epidemic_details)
        additional_patients_str = str(additional_patients)
        
        analysis_prompt = f"""
Analyze the hospital patient surge for {hospital_name_str} based on this comprehensive data:

PREDICTED PATIENT COUNT: {predicted_patients_str}

WEATHER CONDITIONS:
- Temperature: {temp_min_str}°C to {temp_max_str}°C
- Humidity: {humidity_str}%
- Weather: {weather_desc_str}

AIR QUALITY:
- Real AQI: {real_aqi_str} (0-50=Good, 51-100=Moderate, 101-150=Unhealthy for Sensitive, 151-200=Unhealthy, 201-300=Very Unhealthy, 301+=Hazardous)
- PM2.5: {pm25_str} μg/m³
- PM10: {pm10_str} μg/m³

EPIDEMIC SITUATION:
- Recent Epidemics: {epidemics_found_str}
- Impact Severity: {epidemic_impact_str}/100
- Additional Patients from Epidemics: +{additional_patients_str}
- Details: {epidemic_details_str}

CURRENT HOSPITAL EQUIPMENT:
{equipment_str}

CURRENT HOSPITAL STAFFING:
{staff_str}

Based on the predicted patient surge, environmental conditions, epidemic risks, and current hospital resources, provide:

1. SURGE LEVEL ASSESSMENT (Low/Moderate/High/Critical)
2. KEY CONTRIBUTING FACTORS (weather, air quality, epidemics)
3. EQUIPMENT RECOMMENDATIONS:
   - Which equipment needs to be increased/refilled
   - Priority equipment based on expected conditions (respiratory issues from poor AQI, heat-related from high temps, etc.)
   - Quantity recommendations
4. STAFFING RECOMMENDATIONS:
   - Which specialists will be most needed (pulmonologists for air quality issues, infectious disease for epidemics, etc.)
   - Shift adjustments needed
   - Additional staff requirements
5. IMMEDIATE ACTIONS for hospital preparedness
6. EPIDEMIC-SPECIFIC PREPARATIONS (if applicable)

Make recommendations specific to the surge level and environmental factors. Be practical and actionable.
"""
        
        # Use LangChain string parser followed by custom formatting
        llm_chain = llm | string_parser
        analysis_raw = llm_chain.invoke(analysis_prompt)
        # Apply custom formatting to remove markdown and improve display
        analysis = formatted_parser.parse(analysis_raw)
        
        # Create final response with string-parsed values
        final_response_raw = f"""
📊 Hospital Surge Analysis for {hospital_name_str}

📍 Location: {location_str}

👥 Predicted Patient Count: {predicted_patients_str}

🔍 Surge Analysis:
{analysis}

---
✅ Analysis complete! 

💬 I can now help you with hospital management questions. Ask me about:
• Staffing adjustments needed
• Equipment resource allocation  
• Emergency preparedness steps
• Operational efficiency improvements
• Patient flow management
• Department-specific recommendations

What would you like to discuss about managing this surge?
        """
        
        # Parse final response through both parsers for clean formatting
        final_response_parsed = string_parser.parse(final_response_raw)
        final_response_str = formatted_parser.parse(final_response_parsed)
        
        # Parse coordinates through string conversion
        lat_str = str(location_data["lat"])
        lon_str = str(location_data["lon"])
        
        return {
            **state,
            "hospital_name": hospital_name_str,
            "hospital_location": location_str,
            "coordinates": {"lat": float(lat_str), "lon": float(lon_str)},
            "weather_data": weather_data,
            "aqi_data": aqi_data,
            "predicted_patients": int(float(predicted_patients_str)),
            "epidemic_data": {
                "found": epidemics_found,
                "impact": epidemic_impact,
                "details": epidemic_details,
                "additional_patients": additional_patients
            },
            "hospital_equipment": equipment_data,
            "hospital_staff": staff_data,
            "analysis": analysis,
            "analysis_complete": True,
            "chat_context": f"Initial analysis completed for {hospital_name_str}. Predicted patients: {predicted_patients_str}. Location: {location_str}.",
            "messages": messages + [AIMessage(content=final_response_str)]
        }
        
    except Exception as e:
        error_msg_raw = f"❌ Error occurred: {str(e)}"
        # Parse error message through both parsers for consistency
        error_parsed = string_parser.parse(error_msg_raw)
        error_msg = formatted_parser.parse(error_parsed)
        return {
            **state,
            "error": str(e),
            "analysis_complete": False,
            "chat_context": "",
            "messages": messages + [AIMessage(content=str(error_msg))]
        }
def create_hospital_agent():
    """
    Create and return the LangGraph workflow
    """
    workflow = StateGraph(GraphState)
    
    # Add single comprehensive node
    workflow.add_node("process", process_hospital_workflow)
    
    # Set entry point
    workflow.set_entry_point("process")
    
    # Add edge to END
    workflow.add_edge("process", END)
    
    # Compile the graph
    app = workflow.compile()
    
    return app


def run_hospital_agent():
    """
    Run the hospital agent interactively with continuous conversation support
    """
    agent = create_hospital_agent()
    
    # Initialize state
    result = GraphState(
        messages=[],
        hospital_name="",
        hospital_location="",
        coordinates={},
        weather_data={},
        aqi_data={},
        predicted_patients=0,
        epidemic_data={},
        hospital_equipment=[],
        hospital_staff=[],
        analysis="",
        analysis_complete=False,
        chat_context="",
        error=""
    )
    
    print("🏥 Hospital Patient Surge Prediction & Management Agent")
    print("=" * 60)
    
    # Get initial response
    result = agent.invoke(result)
    print("Agent:", result["messages"][-1].content)
    
    # Continuous conversation loop
    while True:
        user_input = input("\nYou: ").strip()
        
        # Exit commands
        if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
            print("Agent: Goodbye! Stay safe and manage your hospital effectively! 👋")
            break
        
        if not user_input:
            print("Agent: Please provide your question or type 'quit' to exit.")
            continue
        
        # Add user message to state and process
        result["messages"].append(HumanMessage(content=user_input))
        
        # Run the agent with user input
        try:
            result = agent.invoke(result)
            print("\nAgent:", result["messages"][-1].content)
            
            # Show memory status after analysis is complete
            if result.get("analysis_complete", False):
                print(f"\n💾 [Chat Memory Active - Hospital: {result.get('hospital_name', 'N/A')}]")
                
        except Exception as e:
            print(f"\nAgent: Sorry, I encountered an error: {str(e)}")
            print("Please try rephrasing your question or type 'quit' to exit.")
            
        # Show help after initial analysis
        if result.get("analysis_complete", False) and len(result.get("messages", [])) == 4:  # First chat turn
            print("\n💡 Tip: You can now ask management questions like:")
            print("   • 'How should we adjust staffing for this surge?'")
            print("   • 'What equipment should we prioritize?'")
            print("   • 'How can we improve patient flow?'")
            print("   • 'What emergency protocols should we activate?'")


if __name__ == "__main__":
    run_hospital_agent()