"""
Patient Count Prediction Module

This module provides a function to predict patient count based on environmental
and festival data using a pre-trained XGBoost model.

Usage:
    from patient_predictor import predict_patient_count
    
    result = predict_patient_count(
        AQI=150,
        pm2_5=75.5,
        pm10=120.0,
        pollution_index=1.8,
        is_festival=0,
        festival_name=None,  # or 'Holi', 'Diwali', etc.
        temperature=25.5,
        humidity=65
    )
"""

import pandas as pd
import numpy as np
import joblib
import json
import os
from typing import Optional, Union

class PatientPredictor:
    def __init__(self, model_path='patient_count_model.pkl', 
                 columns_path='model_columns.json',
                 categorical_path='categorical_info.json'):
        """
        Initialize the predictor with the trained model and metadata.
        
        Args:
            model_path: Path to the saved model file
            columns_path: Path to the model columns JSON file
            categorical_path: Path to the categorical information JSON file
        """
        # Get the directory where this script is located
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Make paths relative to the script directory
        self.model_path = os.path.join(script_dir, model_path)
        self.columns_path = os.path.join(script_dir, columns_path)
        self.categorical_path = os.path.join(script_dir, categorical_path)
        
        # Load the model and metadata
        self._load_model_and_metadata()
    
    def _load_model_and_metadata(self):
        """Load the trained model and required metadata."""
        try:
            # Load the trained model
            self.model = joblib.load(self.model_path)
            
            # Load model columns
            with open(self.columns_path, 'r') as f:
                self.model_columns = json.load(f)
            
            # Load categorical information
            with open(self.categorical_path, 'r') as f:
                self.categorical_info = json.load(f)
            
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Required file not found: {e}")
        except Exception as e:
            raise Exception(f"Error loading model or metadata: {e}")
    
    def _encode_categorical_features(self, festival_name, season, weather):
        """
        One-hot encode categorical features.
        
        Args:
            festival_name: Festival name or None
            season: Season name
            weather: Weather condition
            
        Returns:
            Dictionary with encoded features
        """
        encoded_features = {}
        
        # Encode festival_name
        festival = 'No_Festival' if festival_name is None else festival_name
        for fest in self.categorical_info['festival_names']:
            encoded_features[f'festival_{fest}'] = 1 if fest == festival else 0
        
        # Encode season
        for seas in self.categorical_info['seasons']:
            encoded_features[f'season_{seas}'] = 1 if seas == season else 0
        
        # Encode weather
        for weath in self.categorical_info['weather_types']:
            encoded_features[f'weather_{weath}'] = 1 if weath == weather else 0
            
        return encoded_features
    
    def _determine_season(self, temperature):
        """
        Determine season based on temperature (simplified logic).
        You might want to use date-based logic in a real application.
        
        Args:
            temperature: Temperature in Celsius
            
        Returns:
            Season name
        """
        if temperature < 15:
            return 'Winter'
        elif temperature < 25:
            return 'Post-Monsoon'
        elif temperature < 35:
            return 'Summer'
        else:
            return 'Monsoon'
    
    def _determine_weather(self, temperature, humidity):
        """
        Determine weather condition based on temperature and humidity (simplified logic).
        In a real application, you might use more sophisticated weather data.
        
        Args:
            temperature: Temperature in Celsius
            humidity: Humidity percentage
            
        Returns:
            Weather condition
        """
        if humidity > 80:
            return 'Humid'
        elif humidity > 70:
            return 'Cloudy'
        elif temperature > 35:
            return 'Hot'
        elif humidity < 40:
            return 'Clear'
        else:
            return 'Clear'  # Default
    
    def predict(self, AQI, pm2_5, pm10, pollution_index, is_festival, 
                festival_name=None, temperature=20, humidity=50, 
                season=None, weather=None, epidemic_index=0.1):
        """
        Predict patient count based on input parameters.
        
        Args:
            AQI: Air Quality Index
            pm2_5: PM2.5 concentration
            pm10: PM10 concentration
            pollution_index: Pollution index
            is_festival: 1 if festival day, 0 otherwise
            festival_name: Name of festival (None if not a festival)
            temperature: Temperature in Celsius
            humidity: Humidity percentage
            season: Season (if None, will be determined from temperature)
            weather: Weather condition (if None, will be determined from temp/humidity)
            epidemic_index: Epidemic index (default 0.1)
            
        Returns:
            Dictionary with prediction and confidence information
        """
        try:
            # Determine season and weather if not provided
            if season is None:
                season = self._determine_season(temperature)
            
            if weather is None:
                weather = self._determine_weather(temperature, humidity)
            
            # Validate inputs
            if season not in self.categorical_info['seasons']:
                raise ValueError(f"Invalid season: {season}. Must be one of {self.categorical_info['seasons']}")
            
            if weather not in self.categorical_info['weather_types']:
                raise ValueError(f"Invalid weather: {weather}. Must be one of {self.categorical_info['weather_types']}")
            
            if festival_name is not None and festival_name not in ['Christmas', 'Diwali', 'Dussehra', 'Holi']:
                raise ValueError(f"Invalid festival_name: {festival_name}. Must be one of ['Christmas', 'Diwali', 'Dussehra', 'Holi'] or None")
            
            # Create base features
            features = {
                'AQI': AQI,
                'pm2_5': pm2_5,
                'pm10': pm10,
                'pollution_index': pollution_index,
                'is_festival': is_festival,
                'temperature_c': temperature,
                'humidity_pct': humidity,
                'epidemic_index': epidemic_index
            }
            
            # Add encoded categorical features
            encoded_features = self._encode_categorical_features(festival_name, season, weather)
            features.update(encoded_features)
            
            # Create DataFrame with all required columns
            feature_df = pd.DataFrame([features])
            
            # Ensure all model columns are present and in correct order
            for col in self.model_columns:
                if col not in feature_df.columns:
                    feature_df[col] = 0
            
            # Reorder columns to match model training
            feature_df = feature_df[self.model_columns]
            
            # Make prediction
            prediction = self.model.predict(feature_df)[0]
            
            # Return results
            return {
                'predicted_patient_count': round(prediction, 2),
                'input_features': {
                    'AQI': AQI,
                    'pm2_5': pm2_5,
                    'pm10': pm10,
                    'pollution_index': pollution_index,
                    'is_festival': is_festival,
                    'festival_name': festival_name,
                    'temperature': temperature,
                    'humidity': humidity,
                    'season': season,
                    'weather': weather,
                    'epidemic_index': epidemic_index
                },
                'status': 'success'
            }
            
        except Exception as e:
            return {
                'predicted_patient_count': None,
                'error': str(e),
                'status': 'error'
            }

# Global predictor instance
_predictor = None

def predict_patient_count(AQI, pm2_5, pm10, pollution_index, is_festival, 
                         festival_name=None, temperature=20, humidity=50,
                         season=None, weather=None, epidemic_index=0.1):
    """
    Convenience function to predict patient count.
    
    Args:
        AQI: Air Quality Index
        pm2_5: PM2.5 concentration (note: corrected from pm3_5 in request)
        pm10: PM10 concentration
        pollution_index: Pollution index
        is_festival: 1 if festival day, 0 otherwise
        festival_name: Name of festival (None, 'Christmas', 'Diwali', 'Dussehra', 'Holi')
        temperature: Temperature in Celsius
        humidity: Humidity percentage
        season: Season (optional, will be auto-determined if None)
        weather: Weather condition (optional, will be auto-determined if None)
        epidemic_index: Epidemic index (default 0.1)
        
    Returns:
        Dictionary with prediction results
    """
    global _predictor
    
    # Initialize predictor if not already done
    if _predictor is None:
        _predictor = PatientPredictor()
    
    return _predictor.predict(
        AQI=AQI,
        pm2_5=pm2_5,
        pm10=pm10,
        pollution_index=pollution_index,
        is_festival=is_festival,
        festival_name=festival_name,
        temperature=temperature,
        humidity=humidity,
        season=season,
        weather=weather,
        epidemic_index=epidemic_index
    )

if __name__ == "__main__":
    # Example usage
    print("Patient Count Predictor - Test Mode")
    print("=" * 50)
    
    # Test case 1: Regular day
    result1 = predict_patient_count(
        AQI=150,
        pm2_5=75.5,
        pm10=120.0,
        pollution_index=1.8,
        is_festival=0,
        festival_name=None,
        temperature=25.5,
        humidity=65
    )
    
    print("Test 1 - Regular day:")
    print(f"Predicted patient count: {result1['predicted_patient_count']}")
    print(f"Status: {result1['status']}")
