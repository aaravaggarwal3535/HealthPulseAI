import requests
import os
import pandas as pd
from dotenv import load_dotenv
from patient_count_model.patient_predictor import predict_patient_count
load_dotenv()

def weather(location="delhi", WEATHER_API_KEY=None):
    """
    inputs: location:str
    outputs: dict with keys date, temp_max, temp_min, humidity, visibility, windspeed, uvindex, weather
    """
    if WEATHER_API_KEY is None:
        WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
        if not WEATHER_API_KEY:
            raise ValueError("Weather API key not found. Please set WEATHER_API_KEY in .env file")
    response = requests.get(f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{location}?key={WEATHER_API_KEY}")
    data = response.json().get('days')[0]
    date = data.get('datetime')
    temp_max = (data.get('tempmax') - 32) * 5.0/9.0
    temp_min = (data.get('tempmin') - 32) * 5.0/9.0
    humidity = data.get('humidity')
    visibility = data.get('visibility')
    windspeed = data.get('windspeed')
    uvindex = data.get('uvindex')
    weather = data.get('conditions')
    data = {
        "date": date,
        "temp_max": round(temp_max, 2),
        "temp_min": round(temp_min, 2),
        "humidity": humidity,
        "visibility": visibility,
        "windspeed": windspeed,
        "uvindex": uvindex,
        "weather": weather
    }
    return data

def aqi(lat=28.61394, lon=77.20902, AQI_API_KEY=None):
    """
    inputs: lat:int, lon:int
    outputs: dict with keys longitude, latitude, aqi, co, no, no2, o3, so2, pm2_5, pm10, nh3
    """
    if AQI_API_KEY is None:
        AQI_API_KEY = os.getenv('AQI_API_KEY')
        if not AQI_API_KEY:
            raise ValueError("AQI API key not found. Please set AQI_API_KEY in .env file")
    response = requests.get(f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={AQI_API_KEY}")
    data = response.json()
    longitude = data['coord']['lon']
    latitude = data['coord']['lat']
    aqi = data['list'][0]['main']['aqi']
    co = data['list'][0]['components']['co']
    no = data['list'][0]['components']['no']
    no2 = data['list'][0]['components']['no2']
    o3 = data['list'][0]['components']['o3']
    so2 = data['list'][0]['components']['so2']
    pm2_5 = data['list'][0]['components']['pm2_5']
    pm10 = data['list'][0]['components']['pm10']
    nh3 = data['list'][0]['components']['nh3']
    data = {
        "longitude": longitude,
        "latitude": latitude,
        "aqi": aqi,
        "co": co,
        "no": no,
        "no2": no2,
        "o3": o3,
        "so2": so2,
        "pm2_5": pm2_5,
        "pm10": pm10,
        "nh3": nh3
    }
    return data

def patient_count(aqi, pm2_5, pm10, i_festival, festival_name, temp_max, temp_min, humidity) -> int:
    """
    inputs: aqi:int, pm2_5:int, pm10:int, i_festival:bool, festival_name:str, temp_max:int, temp_min:int, humidity:int
    outputs: predicted_patient_count:int
    """
    result = predict_patient_count( 
        AQI=aqi,
        pm2_5=pm2_5,
        pm10=pm10,
        pollution_index=(aqi + pm2_5 + pm10)/3,
        is_festival=i_festival,
        festival_name=festival_name,
        temperature=(temp_max + temp_min)/2,
        humidity=humidity
        )
    return int(round(result['predicted_patient_count'], 0))

def hospital_equipment_data():
    """
    inputs: None
    outputs: list of dicts with keys equipment_id, equipment_name, quantity_available
    """
    df = pd.read_csv('hospital_data/hospital_equipment.csv')
    json_data = df.to_dict(orient='records')
    return json_data

def hospital_staff_data():
    """
    inputs: None
    outputs: list of dicts with keys staff_id, staff_name, role, shift
    """
    df = pd.read_csv('hospital_data/hospital_staff.csv')
    json_data = df.to_dict(orient='records')
    return json_data

