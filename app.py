import warnings
warnings.filterwarnings("ignore")
import streamlit as st
import folium
from streamlit_folium import folium_static
import requests
from datetime import datetime, timedelta
import time
import json
import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
import plotly.graph_objects as go  # Added for line chart

# ============================================
# INTELLIGENT ALERT SYSTEM FOR RAINFALL
# Using Weather Data, Traffic Patterns & Machine Learning
# ============================================

# Weather API Keys and URLs
WEATHERAPI_KEY = "030826ab230343c795782257251312"
OPENMETEO_URL = "https://api.open-meteo.com/v1/forecast"
OPENWEATHER_KEY = ""

# ============================================
# INTELLIGENT ALERT SYSTEM CLASS
# ============================================

class IntelligentAlertSystem:
    def __init__(self):
        self.alerts = []
        self.risk_levels = {
            "LOW": {"color": "🟢", "score": 0},
            "MEDIUM": {"color": "🟡", "score": 30},
            "HIGH": {"color": "🔴", "score": 50}
        }
        
    def analyze_risk(self, weather_data, traffic_data, location_type="urban"):
        """Analyze multiple risk factors and return overall risk assessment"""
        self.alerts = []
        risk_score = 0
        details = []
        
        # 1. Rainfall risk analysis
        if weather_data.get('precipitation', 0) > 20:
            risk_score += 30
            self.alerts.append("🌧️ Heavy Rainfall Alert (>20mm)")
            details.append(f"Rainfall intensity: {weather_data.get('precipitation', 0):.1f}mm")
            
        elif weather_data.get('precipitation', 0) > 10:
            risk_score += 15
            self.alerts.append("🌧️ Moderate Rainfall Alert")
            
        elif weather_data.get('precipitation', 0) > 5:
            risk_score += 5
            self.alerts.append("🌧️ Light Rainfall Alert")
        
        # 2. Traffic congestion risk
        if 'traffic_level' in traffic_data:
            if traffic_data['traffic_level'] >= 4:
                risk_score += 25
                self.alerts.append("🚗 Severe Traffic Alert")
                details.append("Traffic level: Severe (Level 4)")
            elif traffic_data['traffic_level'] >= 3:
                risk_score += 15
                self.alerts.append("🚗 Heavy Traffic Alert")
                
        # 3. Wind speed risk
        if weather_data.get('wind_speed', 0) > 25:
            risk_score += 20
            self.alerts.append("💨 Strong Wind Alert (>25 km/h)")
            details.append(f"Wind speed: {weather_data.get('wind_speed', 0):.1f} km/h")
            
        elif weather_data.get('wind_speed', 0) > 15:
            risk_score += 10
            self.alerts.append("💨 Moderate Wind Alert")
        
        # 4. Flood risk
        if 'flood_risk' in traffic_data:
            if traffic_data['flood_risk'] >= 2:
                risk_score += 35
                self.alerts.append("🌊 High Flood Risk Alert")
            elif traffic_data['flood_risk'] >= 1:
                risk_score += 20
                self.alerts.append("🌊 Medium Flood Risk Alert")
        
        # 5. Accident probability risk
        if 'accident_prob' in traffic_data:
            if traffic_data['accident_prob'] > 40:
                risk_score += 30
                self.alerts.append("⚠️ High Accident Risk Alert")
                details.append(f"Accident probability: {traffic_data['accident_prob']:.1f}%")
            elif traffic_data['accident_prob'] > 20:
                risk_score += 15
        
        # 6. Location-specific risks
        if location_type == "school_zone":
            risk_score += 10
            self.alerts.append("🏫 School Zone - Extra Caution")
        elif location_type == "mountain_road":
            risk_score += 15
            self.alerts.append("⛰️ Mountain Road - Reduced Visibility")
        elif location_type == "coastal":
            risk_score += 10
            self.alerts.append("🌊 Coastal Area - Wind Gusts")
        
        # 7. Time-based risks
        current_hour = datetime.now().hour
        if 18 <= current_hour <= 23 or 0 <= current_hour <= 6:  # Night time
            risk_score += 10
            self.alerts.append("🌙 Night Driving - Reduced Visibility")
        
        # Classify overall risk level
        if risk_score >= self.risk_levels["HIGH"]["score"]:
            risk_level = "🔴 HIGH RISK"
        elif risk_score >= self.risk_levels["MEDIUM"]["score"]:
            risk_level = "🟡 MEDIUM RISK"
        else:
            risk_level = "🟢 LOW RISK"
        
        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "alerts": self.alerts,
            "details": details,
            "alert_count": len(self.alerts)
        }
    
    def generate_intelligent_recommendations(self, risk_data, time_of_day, location_type, user_type="driver"):
        """Generate context-aware recommendations"""
        recommendations = []
        
        risk_level = risk_data["risk_level"]
        
        # Universal recommendations based on risk level
        if risk_level == "🔴 HIGH RISK":
            recommendations.append("⛔ Avoid non-essential travel")
            recommendations.append("📱 Keep emergency contacts handy")
            recommendations.append("🔋 Ensure mobile phone is charged")
            recommendations.append("🆘 Know emergency services numbers")
            
            if "🌊 High Flood Risk Alert" in risk_data["alerts"]:
                recommendations.append("💧 Avoid low-lying and flood-prone areas")
                recommendations.append("🚗 Do not drive through flooded roads")
                
            if "💨 Strong Wind Alert" in risk_data["alerts"]:
                recommendations.append("🌳 Stay away from trees and power lines")
                recommendations.append("🪟 Secure outdoor furniture and objects")
                
        elif risk_level == "🟡 MEDIUM RISK":
            recommendations.append("🚗 Drive with extra caution")
            recommendations.append("📏 Increase following distance")
            recommendations.append("🚦 Allow extra travel time")
            recommendations.append("🌧️ Use headlights in rain")
        
        # Time-based recommendations
        if time_of_day == "night":
            recommendations.append("💡 Use full headlight system")
            recommendations.append("👀 Watch for pedestrians and animals")
            recommendations.append("🚶 Reduce speed in residential areas")
            
        elif time_of_day == "morning_rush":
            recommendations.append("⏰ Leave earlier than usual")
            recommendations.append("🚌 Expect school bus delays")
            recommendations.append("🏫 School zones are active")
            
        elif time_of_day == "evening_rush":
            recommendations.append("🚗 Expect heavy commuter traffic")
            recommendations.append("🕔 Plan for longer commute times")
        
        # Location-specific recommendations
        if location_type == "school_zone":
            recommendations.append("👨‍👩‍👧‍👦 Watch for children crossing")
            recommendations.append("🚸 Obey reduced speed limits")
            recommendations.append("🛑 Stop for school buses")
            
        elif location_type == "highway":
            recommendations.append("🛣️ Maintain safe highway speeds")
            recommendations.append("🚛 Be cautious of trucks and trailers")
            recommendations.append("🔄 Use turn signals early")
            
        elif location_type == "urban":
            recommendations.append("🚥 Watch for traffic signals")
            recommendations.append("🚶 Yield to pedestrians")
            recommendations.append("🅿️ Allow extra time for parking")
        
        # User type specific recommendations
        if user_type == "driver":
            recommendations.append("🚗 Check tire tread and pressure")
            recommendations.append("⛽ Ensure sufficient fuel")
            recommendations.append("🧊 Clear all windows of fog/ice")
            
            if risk_level != "🟢 LOW RISK":
                recommendations.append("📱 Avoid using phone while driving")
                recommendations.append("🎵 Reduce music volume for better awareness")
                
        elif user_type == "public_transport":
            recommendations.append("🚌 Check for service updates")
            recommendations.append("🕒 Allow extra waiting time")
            recommendations.append("💰 Have exact change or card ready")
            
        elif user_type == "cyclist":
            recommendations.append("🚴 Use reflective clothing")
            recommendations.append("🛡️ Wear helmet and protective gear")
            recommendations.append("🚲 Use bike lanes when available")
            
        elif user_type == "pedestrian":
            recommendations.append("🚶 Use sidewalks and crosswalks")
            recommendations.append("👁️ Make eye contact with drivers")
            recommendations.append("📱 Avoid distractions while walking")
        
        # Weather-specific recommendations
        if "🌧️" in str(risk_data["alerts"]):
            recommendations.append("☔ Carry umbrella or raincoat")
            recommendations.append("👟 Wear waterproof footwear")
            recommendations.append("🚗 Windshield wipers should be functional")
            
        if "💨" in str(risk_data["alerts"]):
            recommendations.append("🎒 Secure loose items")
            recommendations.append("🧢 Hold onto hats and accessories")
            
        if "🌊" in str(risk_data["alerts"]):
            recommendations.append("🧦 Keep feet dry")
            recommendations.append("📦 Move valuables to higher ground")
        
        return recommendations

# ============================================
# TRAFFIC PATTERN ANALYZER
# ============================================

class TrafficPatternAnalyzer:
    def __init__(self):
        self.patterns = {
            "morning_rush": {"start": 7, "end": 9, "multiplier": 1.5},
            "evening_rush": {"start": 16, "end": 18, "multiplier": 1.8},
            "weekend": {"multiplier": 0.7},
            "holiday": {"multiplier": 0.5},
            "school_hours": {"start": 8, "end": 14, "multiplier": 1.2}
        }
        
    def analyze_traffic_patterns(self, weather_data, current_time=None, day_of_week=None):
        """Analyze traffic patterns based on time and weather"""
        if current_time is None:
            current_time = datetime.now()
            
        if day_of_week is None:
            day_of_week = current_time.weekday()
        
        hour = current_time.hour
        is_weekend = day_of_week >= 5  # Saturday=5, Sunday=6
        is_rush_hour = False
        pattern_multiplier = 1.0
        patterns_active = []
        
        # Check for morning rush hour
        if self.patterns["morning_rush"]["start"] <= hour <= self.patterns["morning_rush"]["end"]:
            pattern_multiplier *= self.patterns["morning_rush"]["multiplier"]
            patterns_active.append("Morning Rush Hour")
            is_rush_hour = True
            
        # Check for evening rush hour
        if self.patterns["evening_rush"]["start"] <= hour <= self.patterns["evening_rush"]["end"]:
            pattern_multiplier *= self.patterns["evening_rush"]["multiplier"]
            patterns_active.append("Evening Rush Hour")
            is_rush_hour = True
            
        # Weekend adjustment
        if is_weekend:
            pattern_multiplier *= self.patterns["weekend"]["multiplier"]
            patterns_active.append("Weekend Traffic")
        
        # School hours (weekdays only)
        if not is_weekend and self.patterns["school_hours"]["start"] <= hour <= self.patterns["school_hours"]["end"]:
            pattern_multiplier *= self.patterns["school_hours"]["multiplier"]
            patterns_active.append("School Hours")
        
        # Weather impact on traffic
        weather_impact = self._calculate_weather_impact(weather_data, is_rush_hour)
        pattern_multiplier *= weather_impact["multiplier"]
        
        if weather_impact["description"]:
            patterns_active.append(weather_impact["description"])
        
        return {
            "pattern_multiplier": pattern_multiplier,
            "patterns_active": patterns_active,
            "is_rush_hour": is_rush_hour,
            "weather_impact": weather_impact,
            "hour": hour,
            "day_of_week": day_of_week,
            "is_weekend": is_weekend
        }
    
    def _calculate_weather_impact(self, weather_data, is_rush_hour):
        """Calculate how weather affects traffic patterns"""
        rain_intensity = weather_data.get('precipitation', 0)
        wind_speed = weather_data.get('wind_speed', 0)
        visibility = weather_data.get('visibility', 10)
        
        multiplier = 1.0
        description = ""
        
        # Rain impact
        if rain_intensity > 20:
            multiplier *= 2.0  # Severe traffic
            description = "Heavy Rain Impact"
        elif rain_intensity > 10:
            multiplier *= 1.5  # Heavy traffic
            description = "Moderate Rain Impact"
        elif rain_intensity > 5:
            multiplier *= 1.2  # Some traffic
            if not description:
                description = "Light Rain Impact"
        
        # Wind impact
        if wind_speed > 25:
            multiplier *= 1.3
            if description:
                description += " + Strong Winds"
            else:
                description = "Strong Wind Impact"
        
        # Visibility impact
        if visibility < 2:
            multiplier *= 1.8
            if description:
                description += " + Low Visibility"
            else:
                description = "Low Visibility Impact"
        elif visibility < 5:
            multiplier *= 1.3
        
        # Combined with rush hour
        if is_rush_hour and (rain_intensity > 5 or wind_speed > 20 or visibility < 5):
            multiplier *= 1.5
            description += " (Worsened by Rush Hour)"
        
        return {
            "multiplier": multiplier,
            "description": description,
            "rain_intensity": rain_intensity,
            "wind_speed": wind_speed,
            "visibility": visibility
        }

# ============================================
# SIMPLIFIED MACHINE LEARNING MODELS (8 FEATURES)
# ============================================

class RainImpactPredictor:
    def __init__(self):
        # Initialize models
        self.traffic_model = None
        self.accident_model = None
        self.environment_model = None
        self.transport_delay_model = None
        self.flood_risk_model = None
        
        # Initialize models
        self.initialize_models()
    
    def initialize_models(self):
        """Initialize or train models with 8 features"""
        try:
            # Try to load trained models
            self.traffic_model = joblib.load('traffic_model_8features.pkl')
            self.accident_model = joblib.load('accident_model_8features.pkl')
            self.environment_model = joblib.load('environment_model_8features.pkl')
            self.transport_delay_model = joblib.load('transport_delay_model_8features.pkl')
            self.flood_risk_model = joblib.load('flood_risk_model_8features.pkl')
            print("ML models (8 features) loaded successfully!")
            
        except:
            # If no trained models exist, train simple models with 8 features
            print("Training new ML models with 8 features...")
            self.train_models()
    
    def generate_training_data(self):
        """Generate training data with 8 features"""
        np.random.seed(42)
        n_samples = 500
        
        # 8 input features (not 13)
        rain_intensity = np.random.uniform(0, 50, n_samples)  # rain intensity (mm)
        rain_duration = np.random.uniform(0, 24, n_samples)   # rain duration (hours)
        wind_speed = np.random.uniform(0, 60, n_samples)      # wind speed (km/h)
        temperature = np.random.uniform(0, 35, n_samples)     # temperature
        humidity = np.random.uniform(30, 100, n_samples)      # humidity
        road_type = np.random.choice([1, 2, 3], n_samples)    # road type (1=highway, 2=main, 3=local)
        time_of_day = np.random.uniform(0, 24, n_samples)     # time of day
        day_of_week = np.random.randint(0, 7, n_samples)      # day of week
        
        # Training data with 8 features
        X = np.column_stack([
            rain_intensity, rain_duration, wind_speed,
            temperature, humidity, road_type,
            time_of_day, day_of_week
        ])
        
        # Target data (Labels/Targets)
        
        # 1. Traffic congestion (1=light, 2=moderate, 3=heavy, 4=severe)
        traffic_level = np.zeros(n_samples)
        for i in range(n_samples):
            base = 1
            if rain_intensity[i] > 20:
                base += 2
            elif rain_intensity[i] > 10:
                base += 1
            
            if 7 <= time_of_day[i] <= 9 or 16 <= time_of_day[i] <= 18:
                base += 1  # rush hour
            
            traffic_level[i] = min(int(base), 4)
        
        # 2. Accident probability (0-100%)
        accident_prob = np.clip(
            rain_intensity * 0.5 + 
            wind_speed * 0.3 + 
            (humidity > 80) * 15 + 
            (time_of_day > 18) * 10,
            0, 100
        )
        
        # 3. Air quality (1=good, 2=fair, 3=poor)
        air_quality = np.ones(n_samples)
        for i in range(n_samples):
            if rain_intensity[i] > 5:
                air_quality[i] = 1  # rain cleans the air
            elif humidity[i] > 80 and wind_speed[i] < 5:
                air_quality[i] = 3  # stagnant air
            else:
                air_quality[i] = 2
        
        # 4. Transport delay (minutes)
        transport_delay = np.clip(
            rain_intensity * 1.5 + 
            traffic_level * 10 + 
            wind_speed * 0.2,
            0, 120
        )
        
        # 5. Flood risk (0=low, 1=medium, 2=high)
        flood_risk = np.zeros(n_samples)
        for i in range(n_samples):
            if rain_intensity[i] > 40 or (rain_intensity[i] > 20 and rain_duration[i] > 12):
                flood_risk[i] = 2  # high
            elif rain_intensity[i] > 15:
                flood_risk[i] = 1  # medium
            else:
                flood_risk[i] = 0  # low
        
        return X, traffic_level, accident_prob, air_quality, transport_delay, flood_risk
    
    def train_models(self):
        """Train all models with 8 features"""
        # Generate training data
        X, traffic_level, accident_prob, air_quality, transport_delay, flood_risk = self.generate_training_data()
        
        # Train traffic congestion model (classification)
        self.traffic_model = RandomForestClassifier(n_estimators=50, random_state=42)
        self.traffic_model.fit(X, traffic_level)
        
        # Train accident probability model (regression)
        self.accident_model = RandomForestRegressor(n_estimators=50, random_state=42)
        self.accident_model.fit(X, accident_prob)
        
        # Train air quality model (classification)
        self.environment_model = RandomForestClassifier(n_estimators=50, random_state=42)
        self.environment_model.fit(X, air_quality)
        
        # Train transport delay model (regression)
        self.transport_delay_model = RandomForestRegressor(n_estimators=50, random_state=42)
        self.transport_delay_model.fit(X, transport_delay)
        
        # Train flood risk model (classification)
        self.flood_risk_model = RandomForestClassifier(n_estimators=50, random_state=42)
        self.flood_risk_model.fit(X, flood_risk)
        
        # Save models
        joblib.dump(self.traffic_model, 'traffic_model_8features.pkl')
        joblib.dump(self.accident_model, 'accident_model_8features.pkl')
        joblib.dump(self.environment_model, 'environment_model_8features.pkl')
        joblib.dump(self.transport_delay_model, 'transport_delay_model_8features.pkl')
        joblib.dump(self.flood_risk_model, 'flood_risk_model_8features.pkl')
        
        print("ML models (8 features) trained and saved successfully!")
    
    def prepare_features(self, weather_data, road_type=2, time_of_day=None, day_of_week=None):
        """Prepare 8 features for model input"""
        if time_of_day is None:
            time_of_day = datetime.now().hour + datetime.now().minute / 60
        
        if day_of_week is None:
            day_of_week = datetime.now().weekday()
        
        # Prepare 8 features (matching training data)
        features = np.array([[
            weather_data.get('precipitation', 0),      # rain intensity (0)
            3.0,                                        # rain duration (1)
            weather_data.get('wind_speed', 0),         # wind speed (2)
            weather_data.get('temperature', 20),       # temperature (3)
            weather_data.get('humidity', 50),          # humidity (4)
            road_type,                                 # road type (5)
            time_of_day,                               # time of day (6)
            day_of_week                                # day of week (7)
        ]])
        
        return features
    
    def predict_all_impacts(self, weather_data, road_type=2, time_of_day=None, day_of_week=None):
        """Predict all impacts using 8 features"""
        # Prepare features
        features = self.prepare_features(weather_data, road_type, time_of_day, day_of_week)
        
        # Predict all outcomes
        predictions = {
            'traffic_level': int(self.traffic_model.predict(features)[0]),
            'accident_prob': float(self.accident_model.predict(features)[0]),
            'air_quality': int(self.environment_model.predict(features)[0]),
            'transport_delay': float(self.transport_delay_model.predict(features)[0]),
            'flood_risk': int(self.flood_risk_model.predict(features)[0]),
            'features_used': 8
        }
        
        return predictions

# ============================================
# WEATHER FUNCTIONS
# ============================================

def search_location_enhanced(query):
    """Search with multiple geocoding services"""
    try:
        # Try WeatherAPI first
        url = "http://api.weatherapi.com/v1/search.json"
        params = {"key": WEATHERAPI_KEY, "q": query}
        response = requests.get(url, params=params, timeout=3)
        
        if response.status_code == 200:
            data = response.json()
            if data:
                location = data[0]
                return {
                    "name": location.get('name', ''),
                    "country": location.get('country', ''),
                    "lat": float(location.get('lat', 34.4367)),
                    "lon": float(location.get('lon', 35.8497)),
                    "source": "WeatherAPI"
                }
        
        # Try Open-Meteo Geocoding
        url2 = f"https://geocoding-api.open-meteo.com/v1/search?name={query}&count=1"
        response2 = requests.get(url2, timeout=5)
        
        if response2.status_code == 200:
            data2 = response2.json()
            if data2.get('results'):
                loc = data2['results'][0]
                return {
                    "name": loc.get('name', query),
                    "country": loc.get('country', 'Unknown'),
                    "lat": float(loc['latitude']),
                    "lon": float(loc['longitude']),
                    "source": "Open-Meteo"
                }
                
    except Exception as e:
        print(f"Search error: {e}")
    
    # Default to TRIPOLI, Lebanon
    return {
        "name": "Tripoli",
        "country": "Lebanon",
        "lat": 34.4367,
        "lon": 35.8497,
        "source": "Default"
    }

def get_local_time_for_location(lat, lon, location_name=""):
    """Get local time for a specific location"""
    try:
        url = "http://api.weatherapi.com/v1/current.json"
        params = {"key": WEATHERAPI_KEY, "q": f"{lat},{lon}"}
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            location = data.get('location', {})
            
            local_time_str = location.get('localtime', '')
            if local_time_str:
                try:
                    local_time = datetime.strptime(local_time_str, "%Y-%m-%d %H:%M")
                    hour = local_time.hour
                    time_period = "🌅 Morning" if 5 <= hour < 12 else "☀️ Noon" if 12 <= hour < 17 else "🌇 Evening" if 17 <= hour < 21 else "🌙 Night"
                    
                    return {
                        'local_time': local_time,
                        'timezone': location.get('tz_id', 'Unknown'),
                        'source': 'WeatherAPI',
                        'success': True,
                        'time_period': time_period
                    }
                except:
                    pass
    except:
        pass
    
    # Calculate from longitude
    utc_now = datetime.utcnow()
    offset_hours = lon / 15
    
    if "Lebanon" in location_name or "Beirut" in location_name or "Tripoli" in location_name:
        offset_hours = 2
    elif "Saudi" in location_name or "Riyadh" in location_name:
        offset_hours = 3
    elif "Dubai" in location_name or "UAE" in location_name:
        offset_hours = 4
    elif "New York" in location_name or "USA" in location_name:
        offset_hours = -5
    elif "London" in location_name or "UK" in location_name:
        offset_hours = 0
    
    local_time = utc_now + timedelta(hours=offset_hours)
    
    hour = local_time.hour
    time_period = "🌅 Morning" if 5 <= hour < 12 else "☀️ Noon" if 12 <= hour < 17 else "🌇 Evening" if 17 <= hour < 21 else "🌙 Night"
    
    timezone_str = f"UTC{'+' if offset_hours >= 0 else ''}{offset_hours:.0f}"
    
    return {
        'local_time': local_time,
        'timezone': timezone_str,
        'source': 'Calculated from longitude',
        'success': True,
        'time_period': time_period
    }

def get_enhanced_weather_multisource(lat, lon):
    """Get weather data from multiple sources"""
    
    all_data = {}
    
    # SOURCE 1: Open-Meteo
    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,rain,showers,cloud_cover,wind_speed_10m,wind_direction_10m,pressure_msl",
            "hourly": "temperature_2m,precipitation_probability,precipitation,cloud_cover,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
            "timezone": "auto",
            "forecast_days": 3
        }
        
        response = requests.get(OPENMETEO_URL, params=params, timeout=8)
        if response.status_code == 200:
            data = response.json()
            current = data.get('current', {})
            
            all_data['openmeteo'] = {
                "temperature": current.get('temperature_2m', 20),
                "feels_like": current.get('apparent_temperature', 20),
                "humidity": current.get('relative_humidity_2m', 50),
                "wind_speed": current.get('wind_speed_10m', 0),
                "wind_direction": current.get('wind_direction_10m', 0),
                "pressure": current.get('pressure_msl', 1013),
                "precipitation": current.get('precipitation', 0),
                "cloud_cover": current.get('cloud_cover', 0),
                "source": "Open-Meteo"
            }
    except Exception as e:
        print(f"Open-Meteo error: {e}")
    
    # SOURCE 2: WeatherAPI
    try:
        url = "http://api.weatherapi.com/v1/current.json"
        params = {"key": WEATHERAPI_KEY, "q": f"{lat},{lon}"}
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            current = data.get('current', {})
            
            all_data['weatherapi'] = {
                "condition": current.get('condition', {}).get('text', ''),
                "temp_c": current.get('temp_c', 20),
                "feelslike_c": current.get('feelslike_c', 20),
                "humidity": current.get('humidity', 50),
                "wind_kph": current.get('wind_kph', 0),
                "pressure_mb": current.get('pressure_mb', 1013),
                "precip_mm": current.get('precip_mm', 0),
                "cloud": current.get('cloud', 0),
                "uv": current.get('uv', 0),
                "vis_km": current.get('vis_km', 10),
                "gust_kph": current.get('gust_kph', 0),
                "source": "WeatherAPI"
            }
    except Exception as e:
        print(f"WeatherAPI error: {e}")
    
    # Combine data
    combined = {
        "temperature": 20,
        "feels_like": 20,
        "humidity": 50,
        "wind_speed": 0,
        "wind_direction": 0,
        "pressure": 1013,
        "precipitation": 0,
        "cloud_cover": 0,
        "condition": "",
        "uv_index": 0,
        "visibility": 10,
        "gust_speed": 0,
        "sources_used": [],
        "last_updated": datetime.now().strftime("%H:%M"),
        "latitude": lat,
        "longitude": lon
    }
    
    sources_used = []
    
    if 'openmeteo' in all_data:
        om = all_data['openmeteo']
        combined.update({
            "temperature": om.get('temperature', 20),
            "feels_like": om.get('feels_like', 20),
            "humidity": om.get('humidity', 50),
            "wind_speed": om.get('wind_speed', 0),
            "wind_direction": om.get('wind_direction', 0),
            "pressure": om.get('pressure', 1013),
            "precipitation": om.get('precipitation', 0),
            "cloud_cover": om.get('cloud_cover', 0)
        })
        sources_used.append("Open-Meteo")
    
    if 'weatherapi' in all_data:
        wa = all_data['weatherapi']
        combined.update({
            "condition": wa.get('condition', ''),
            "uv_index": wa.get('uv', 0),
            "visibility": wa.get('vis_km', 10),
            "gust_speed": wa.get('gust_kph', 0)
        })
        
        if 'openmeteo' in all_data:
            combined['temperature'] = round((combined['temperature'] + wa.get('temp_c', 20)) / 2, 1)
            combined['feels_like'] = round((combined['feels_like'] + wa.get('feelslike_c', 20)) / 2, 1)
        
        sources_used.append("WeatherAPI")
    
    combined['sources_used'] = sources_used
    
    return combined

def get_detailed_forecast(lat, lon):
    """Get detailed 3-day forecast"""
    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", 
                     "precipitation_sum", "precipitation_probability_max", "wind_speed_10m_max",
                     "sunrise", "sunset", "uv_index_max", "wind_direction_10m_dominant"],
            "timezone": "auto",
            "forecast_days": 3
        }
        
        response = requests.get(OPENMETEO_URL, params=params, timeout=8)
        if response.status_code == 200:
            data = response.json()
            daily = data.get('daily', {})
            
            forecast = []
            for i in range(3):
                weather_code = daily['weather_code'][i]
                condition = get_condition_from_code(weather_code)
                
                date_str = daily['time'][i]
                date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                
                wind_speed = daily['wind_speed_10m_max'][i]
                
                day_data = {
                    "date": date_obj.strftime("%a, %d %b"),
                    "date_obj": date_obj,
                    "day_name": date_obj.strftime("%A"),
                    "temp_max": daily['temperature_2m_max'][i],
                    "temp_min": daily['temperature_2m_min'][i],
                    "precipitation": daily['precipitation_sum'][i],
                    "precip_chance": daily['precipitation_probability_max'][i],
                    "wind_speed": wind_speed,
                    "wind_direction": daily.get('wind_direction_10m_dominant', [0, 0, 0])[i],
                    "condition": condition,
                    "condition_code": weather_code,
                    "sunrise": daily.get('sunrise', ['', '', ''])[i][11:16] if daily.get('sunrise') else "06:00",
                    "sunset": daily.get('sunset', ['', '', ''])[i][11:16] if daily.get('sunset') else "18:00",
                    "uv_index": daily.get('uv_index_max', [0, 0, 0])[i],
                    "has_wind_alert": wind_speed > 25
                }
                forecast.append(day_data)
            
            return forecast
    except Exception as e:
        print(f"Forecast error: {e}")
    
    return None

def get_condition_from_code(code):
    """Convert WMO weather code to condition text"""
    codes = {
        0: "Clear sky",
        1: "Mainly clear", 
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail"
    }
    return codes.get(code, "")

def get_hourly_forecast(lat, lon):
    """Get hourly forecast for next 24 hours"""
    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": ["temperature_2m", "precipitation_probability", "precipitation", 
                      "weather_code", "wind_speed_10m", "wind_direction_10m", "cloud_cover"],
            "timezone": "auto",
            "forecast_days": 2
        }
        
        response = requests.get(OPENMETEO_URL, params=params, timeout=8)
        if response.status_code == 200:
            data = response.json()
            hourly = data.get('hourly', {})
            
            hourly_data = []
            if 'time' in hourly:
                for i in range(24):
                    if i < len(hourly['time']):
                        time_str = hourly['time'][i]
                        hour_time = datetime.strptime(time_str, "%Y-%m-%dT%H:%M")
                        
                        weather_code = hourly['weather_code'][i] if i < len(hourly['weather_code']) else 0
                        condition = get_condition_from_code(weather_code)
                        
                        hour_data = {
                            "time": hour_time.strftime("%H:%M"),
                            "hour": hour_time.strftime("%I %p").lstrip("0").replace(" 0", " "),
                            "temperature": hourly['temperature_2m'][i] if i < len(hourly['temperature_2m']) else 20,
                            "precip_chance": hourly['precipitation_probability'][i] if i < len(hourly['precipitation_probability']) else 0,
                            "precipitation": hourly['precipitation'][i] if i < len(hourly['precipitation']) else 0,
                            "condition": condition,
                            "wind_speed": hourly['wind_speed_10m'][i] if i < len(hourly['wind_speed_10m']) else 0,
                            "wind_direction": hourly['wind_direction_10m'][i] if i < len(hourly['wind_direction_10m']) else 0,
                            "cloud_cover": hourly['cloud_cover'][i] if i < len(hourly['cloud_cover']) else 0
                        }
                        hourly_data.append(hour_data)
            
            return hourly_data
    except Exception as e:
        print(f"Hourly forecast error: {e}")
    
    return None

def get_wind_direction(degrees):
    """Convert degrees to compass direction"""
    directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 
                  'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
    idx = round(degrees / (360. / len(directions))) % len(directions)
    return directions[idx]

def create_advanced_map(lat, lon, map_type="OpenStreetMap", layers=None):
    """Create weather map with multiple layers"""
    
    if layers is None:
        layers = ["precipitation", "clouds", "temperature"]
    
    # Base maps
    base_maps = {
        "OpenStreetMap": "OpenStreetMap",
        "Satellite": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        "Terrain": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
        "Dark": "CartoDB dark_matter"
    }
    
    # Create map
    if map_type in ["Satellite", "Terrain"]:
        m = folium.Map(
            location=[lat, lon],
            zoom_start=10,
            tiles=base_maps[map_type],
            attr="Esri"
        )
    else:
        m = folium.Map(
            location=[lat, lon],
            zoom_start=10,
            tiles=base_maps.get(map_type, "OpenStreetMap")
        )
    
    # Location marker
    folium.Marker(
        [lat, lon],
        popup=f"<b>📍 Location</b><br>Lat: {lat:.4f}<br>Lon: {lon:.4f}",
        tooltip="Click for coordinates",
        icon=folium.Icon(color="red", icon="info-sign")
    ).add_to(m)
    
    # Weather layers
    overlay_layers = {
        "precipitation": {
            "url": "https://tile.openweathermap.org/map/precipitation_new/{z}/{x}/{y}.png",
            "name": "🌧️ Precipitation",
            "attr": "OpenWeatherMap"
        },
        "clouds": {
            "url": "https://tile.openweathermap.org/map/clouds_new/{z}/{x}/{y}.png",
            "name": "☁️ Cloud Cover",
            "attr": "OpenWeatherMap"
        },
        "temperature": {
            "url": "https://tile.openweathermap.org/map/temp_new/{z}/{x}/{y}.png",
            "name": "🌡️ Temperature",
            "attr": "OpenWeatherMap"
        }
    }
    
    for layer_key in layers:
        if layer_key in overlay_layers:
            layer = overlay_layers[layer_key]
            folium.TileLayer(
                tiles=layer["url"],
                attr=layer["attr"],
                name=layer["name"],
                overlay=True,
                control=True
            ).add_to(m)
    
    folium.LayerControl().add_to(m)
    
    return m

# ============================================
# CORRELATION CHART FUNCTION
# ============================================

def create_correlation_chart():
    """Create correlation chart between rainfall and traffic"""
    
    # Sample data for correlation between rain and traffic
    rainfall_levels = np.array([0, 5, 10, 15, 20, 25, 30, 35, 40])
    traffic_levels = np.array([1.0, 1.2, 1.8, 2.5, 3.2, 3.8, 4.2, 4.5, 4.8])
    accident_risk = np.array([5, 10, 25, 40, 60, 75, 85, 90, 95])
    delay_minutes = np.array([0, 5, 15, 25, 40, 55, 70, 85, 100])
    
    fig = go.Figure()
    
    # Add traffic line
    fig.add_trace(go.Scatter(
        x=rainfall_levels, 
        y=traffic_levels,
        mode='lines+markers',
        name='🚗 Traffic Level (1-5)',
        line=dict(color='blue', width=3),
        yaxis='y1'
    ))
    
    # Add accident risk line
    fig.add_trace(go.Scatter(
        x=rainfall_levels, 
        y=accident_risk,
        mode='lines+markers',
        name='⚠️ Accident Risk (%)',
        line=dict(color='red', width=3),
        yaxis='y2'
    ))
    
    # Add delay line
    fig.add_trace(go.Scatter(
        x=rainfall_levels, 
        y=delay_minutes,
        mode='lines+markers',
        name='⏰ Delay (minutes)',
        line=dict(color='orange', width=3),
        yaxis='y3'
    ))
    
    # Update layout
    fig.update_layout(
        title='📈 Correlation Between Rainfall Intensity and Traffic Impact',
        xaxis=dict(title='🌧️ Rainfall Intensity (mm)'),
        yaxis=dict(
            title='🚗 Traffic Level (1-5)',
            titlefont=dict(color='blue'),
            tickfont=dict(color='blue')
        ),
        yaxis2=dict(
            title='⚠️ Accident Risk (%)',
            titlefont=dict(color='red'),
            tickfont=dict(color='red'),
            overlaying='y',
            side='right'
        ),
        yaxis3=dict(
            title='⏰ Delay (min)',
            titlefont=dict(color='orange'),
            tickfont=dict(color='orange'),
            overlaying='y',
            side='right',
            position=0.95
        ),
        hovermode='x unified',
        showlegend=True,
        height=500,
        template='plotly_white'
    )
    
    return fig

# ============================================
# MAIN APPLICATION
# ============================================

# Initialize systems
alert_system = IntelligentAlertSystem()
traffic_analyzer = TrafficPatternAnalyzer()
rain_predictor = RainImpactPredictor()  # Using simplified 8-feature model

# Streamlit App Configuration
st.set_page_config(
    page_title="Intelligent Alert System for Rainfall",
    page_icon="🌧️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72, #2a5298);
        color: white !important;          
        text-align: center;
        padding: 25px;
        font-size: 2.5em;
        font-weight: bold;
        border-radius: 15px;
        margin-bottom: 25px;
        box-shadow: 0 8px 25px rgba(30, 60, 114, 0.4);
        border: 3px solid rgba(255, 255, 255, 0.1);
    }
    
    .intelligent-system-header {
        background: linear-gradient(90deg, #059669, #10b981);
        color: white;
        padding: 20px;
        border-radius: 12px;
        margin: 20px 0;
        text-align: center;
        font-size: 1.8em;
        font-weight: bold;
        box-shadow: 0 6px 20px rgba(5, 150, 105, 0.3);
        border: 2px solid rgba(255, 255, 255, 0.1);
    }
    
    .alert-dashboard {
        background: linear-gradient(135deg, #fef3c7, #fde68a);
        border: 3px solid #f59e0b;
        border-radius: 15px;
        padding: 20px;
        margin: 20px 0;
        box-shadow: 0 8px 25px rgba(245, 158, 11, 0.3);
    }
    
    .risk-high {
        background: linear-gradient(135deg, #fecaca, #fca5a5);
        border: 3px solid #dc2626;
        color: #7f1d1d;
    }
    
    .risk-medium {
        background: linear-gradient(135deg, #fef3c7, #fde68a);
        border: 3px solid #d97706;
        color: #78350f;
    }
    
    .risk-low {
        background: linear-gradient(135deg, #d1fae5, #a7f3d0);
        border: 3px solid #10b981;
        color: #065f46;
    }
    
    .time-display {
        background: linear-gradient(135deg, #e0f2fe, #bae6fd);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        font-weight: bold;
        color: #0369a1;
        margin: 10px 0;
        border: 2px solid #7dd3fc;
        box-shadow: 0 6px 20px rgba(3, 105, 161, 0.15);
    }
    
    .impact-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border: 2px solid #e2e8f0;
        text-align: center;
    }
    
    .traffic-card { border-left: 5px solid #3b82f6; }
    .accident-card { border-left: 5px solid #ef4444; }
    .environment-card { border-left: 5px solid #10b981; }
    .transport-card { border-left: 5px solid #8b5cf6; }
    .flood-card { border-left: 5px solid #f59e0b; }
    
    .forecast-day {
        background: #f8fafc;
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        border: 2px solid #e2e8f0;
    }
    
    .hourly-item {
        background: #f1f5f9;
        border-radius: 8px;
        padding: 10px;
        margin: 5px 0;
        border-left: 4px solid #3b82f6;
    }
    
    .correlation-table {
        background: linear-gradient(135deg, #f0f9ff, #e0f2fe);
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        border: 2px solid #7dd3fc;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">🌧️ Intelligent Alert System for Rainfall</h1>', unsafe_allow_html=True)
st.markdown('<h3 style="text-align: center; color: #4b5563; margin-bottom: 30px;">Weather • Traffic Patterns • Machine Learning Predictions</h3>', unsafe_allow_html=True)

# Initialize session state
if 'current_location' not in st.session_state:
    st.session_state.current_location = {
        "name": "Tripoli, Lebanon",
        "lat": 34.4367,
        "lon": 35.8497,
        "source": "Default"
    }

if 'search_history' not in st.session_state:
    st.session_state.search_history = []

if 'road_type' not in st.session_state:
    st.session_state.road_type = 2

# Get current location
current = st.session_state.current_location

# Get local time
local_time_info = get_local_time_for_location(current['lat'], current['lon'], current['name'])

# Get weather data
weather_data = get_enhanced_weather_multisource(current['lat'], current['lon'])

# Get analysis parameters
analysis_hour = local_time_info['local_time'].hour
analysis_minute = local_time_info['local_time'].minute
analysis_day = local_time_info['local_time'].weekday()
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Get ML predictions (using 8-feature model)
ml_predictions = rain_predictor.predict_all_impacts(
    weather_data, 
    st.session_state.road_type,
    analysis_hour + analysis_minute / 60,
    analysis_day
)

# Analyze traffic patterns
traffic_patterns = traffic_analyzer.analyze_traffic_patterns(
    weather_data,
    datetime.now().replace(hour=analysis_hour, minute=analysis_minute),
    analysis_day
)

# Perform intelligent risk analysis
risk_analysis = alert_system.analyze_risk(
    weather_data,
    ml_predictions,
    "urban"
)

# Generate recommendations
time_period = "morning_rush" if 7 <= analysis_hour <= 9 else "evening_rush" if 16 <= analysis_hour <= 18 else "normal"
recommendations = alert_system.generate_intelligent_recommendations(
    risk_analysis,
    time_period,
    "urban",
    "driver"
)

# Display Local Time
hour = local_time_info['local_time'].hour
if 5 <= hour < 12:
    time_period_display = "🌅 Morning"
    period_emoji = "🌅"
elif 12 <= hour < 17:
    time_period_display = "☀️ Noon"
    period_emoji = "☀️"
elif 17 <= hour < 21:
    time_period_display = "🌇 Evening"
    period_emoji = "🌇"
else:
    time_period_display = "🌙 Night"
    period_emoji = "🌙"

st.markdown(f"""
<div class="time-display">
<div style="display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 15px;">
    <span style="font-size: 1.8em;">🕒</span>
    <span style="font-weight: bold; font-size: 1.4em;">Local Time in {current['name']}</span>
</div>
<div style="text-align: center; margin: 20px 0;">
    <div style="font-size: 1.4em; color: #1e40af; font-weight: 600; margin-bottom: 10px;">{local_time_info['local_time'].strftime('%A, %d %B %Y')}</div>
    <div style="font-size: 3em; font-weight: bold; color: #2563eb; margin: 15px 0; letter-spacing: 2px;">{local_time_info['local_time'].strftime('%H:%M:%S')}</div>
    <div style="display: flex; align-items: center; justify-content: center; gap: 12px; margin-top: 15px; padding: 10px 25px; background: #f8fafc; border-radius: 30px; display: inline-block; border: 2px solid #dbeafe;">
        <span style="font-size: 1.8em;">{period_emoji}</span>
        <span style="font-size: 1.5em; font-weight: bold; color: #7c3aed;">{time_period_display}</span>
    </div>
</div>
<div style="font-size: 0.9em; color: #4b5563; text-align: center; padding-top: 15px; border-top: 2px solid #d1d5db;">
    <strong>Timezone:</strong> {local_time_info['timezone']} • <strong>Source:</strong> {local_time_info['source']}
</div>
</div>
""", unsafe_allow_html=True)

# Display Intelligent Alert Dashboard
st.markdown('<div class="intelligent-system-header">🚨 Intelligent Alert Dashboard</div>', unsafe_allow_html=True)

# Risk Level Display
risk_color_class = "risk-high" if "HIGH" in risk_analysis["risk_level"] else "risk-medium" if "MEDIUM" in risk_analysis["risk_level"] else "risk-low"

st.markdown(f'''
<div class="alert-dashboard {risk_color_class}">
    <div style="text-align: center; margin-bottom: 20px;">
        <div style="font-size: 2.5em; margin-bottom: 10px;">{risk_analysis["risk_level"]}</div>
        <div style="font-size: 1.2em; color: {'#7f1d1d' if 'HIGH' in risk_analysis['risk_level'] else '#78350f' if 'MEDIUM' in risk_analysis['risk_level'] else '#065f46'};">
            Risk Score: {risk_analysis["risk_score"]}/100 • Alerts: {risk_analysis["alert_count"]}
        </div>
    </div>
</div>
''', unsafe_allow_html=True)

# Display Alerts
if risk_analysis["alerts"]:
    st.markdown("### 📢 Active Alerts")
    for alert in risk_analysis["alerts"]:
        if "HIGH" in alert or "Severe" in alert or "Extreme" in alert:
            st.error(f"🔴 {alert}")
        elif "MEDIUM" in alert or "Moderate" in alert or "Heavy" in alert:
            st.warning(f"🟡 {alert}")
        else:
            st.info(f"🔵 {alert}")

# ============================================
# SIDEBAR
# ============================================

with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1146/1146869.png", width=80)
    st.title("⚙️ Controls")
    
    # Search
    st.markdown("### 🔍 Search Location")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        search_input = st.text_input("City", "", placeholder="Enter city...")
    with col2:
        country_input = st.text_input("Country", "", placeholder="Optional")
    
    if st.button("🔎 Search", type="primary"):
        if search_input:
            query = f"{search_input}, {country_input}" if country_input else search_input
            
            with st.spinner(f"Searching {search_input}..."):
                result = search_location_enhanced(query)
                
                st.session_state.current_location = {
                    "name": f"{result['name']}, {result['country']}",
                    "lat": result['lat'],
                    "lon": result['lon'],
                    "source": result['source']
                }
                
                # Add to history
                if len(st.session_state.search_history) >= 6:
                    st.session_state.search_history.pop(0)
                st.session_state.search_history.append({
                    "name": result['name'],
                    "country": result['country'],
                    "time": datetime.now().strftime("%H:%M")
                })
                
                st.success(f"📍 Found via {result['source']}")
                st.rerun()
    
    # Road Type Selection
    st.markdown("### 🛣️ Road Type (ML Analysis)")
    road_options = {
        "Highway": 1,
        "Main Road": 2,
        "Local Road": 3
    }
    
    selected_road = st.selectbox(
        "Select road type for ML analysis:",
        options=list(road_options.keys()),
        index=1
    )
    st.session_state.road_type = road_options[selected_road]
    
    # Time of Day for ML Analysis
    st.markdown("### 🕒 Analysis Time (ML)")
    analysis_hour_input = st.slider("Hour of day:", 0, 23, analysis_hour)
    analysis_minute_input = st.slider("Minute:", 0, 59, analysis_minute)
    
    # Day of Week for ML Analysis
    analysis_day_input = st.selectbox("Day of week:", days, index=analysis_day)
    
    # Quick Cities
    st.markdown("### 🌍 Quick Cities")
    
    quick_cities = [
        ("🇱🇧 Tripoli", "Tripoli, Lebanon"),
        ("🇱🇧 Beirut", "Beirut, Lebanon"),
        ("🇸🇦 Riyadh", "Riyadh, Saudi Arabia"),
        ("🇦🇪 Dubai", "Dubai, UAE"),
        ("🇺🇸 New York", "New York, USA"),
        ("🇬🇧 London", "London, UK")
    ]
    
    for city_name, city_query in quick_cities:
        if st.button(city_name):
            result = search_location_enhanced(city_query)
            st.session_state.current_location = {
                "name": f"{result['name']}, {result['country']}",
                "lat": result['lat'],
                "lon": result['lon'],
                "source": result['source']
            }
            st.rerun()
    
    # Map Settings
    st.markdown("### 🗺️ Map Settings")
    map_type = st.selectbox("Base Map", ["OpenStreetMap", "Satellite", "Terrain"], index=0)
    
    # Weather Layers
    st.markdown("#### 🌧️ Weather Layers")
    show_precip = st.checkbox("Precipitation", value=True)
    show_clouds = st.checkbox("Cloud Cover", value=True)
    show_temp = st.checkbox("Temperature", value=False)
    
    # Forecast Settings
    st.markdown("#### 📈 Forecast Settings")
    show_hourly = st.checkbox("Show Hourly Forecast", value=True)
    show_detailed = st.checkbox("Show Detailed Forecast", value=True)
    
    # Recent Searches
    if st.session_state.search_history:
        st.markdown("### 📍 Recent Searches")
        for idx, search in enumerate(st.session_state.search_history[-3:]):
            if st.button(f"{search['name']} ({search['time']})", key=f"recent_{idx}"):
                result = search_location_enhanced(f"{search['name']}, {search['country']}")
                st.session_state.current_location = {
                    "name": f"{result['name']}, {result['country']}",
                    "lat": result['lat'],
                    "lon": result['lon'],
                    "source": result['source']
                }
                st.rerun()

# ============================================
# MAIN CONTENT - TABS
# ============================================

# Create tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🤖 ML Predictions", 
    "🗺️ Weather Map", 
    "📊 Current Weather", 
    "📈 Forecast Details", 
    "🚨 Advanced Analytics",
    "🌧️🚗 Rainfall-Traffic Correlation"  # New tab
])

with tab1:
    # ML Predictions tab
    st.markdown('<div class="intelligent-system-header">🤖 Machine Learning Predictions</div>', unsafe_allow_html=True)
    
    st.markdown(f"""
    <div style="background: #f8fafc; padding: 15px; border-radius: 10px; margin: 15px 0;">
    <strong>📍 Location:</strong> {current['name']}<br>
    <strong>🛣️ Road Type:</strong> {selected_road}<br>
    <strong>🕒 Analysis Time:</strong> {analysis_hour_input:02d}:{analysis_minute_input:02d} ({analysis_day_input})<br>
    <strong>🌧️ Current Rain:</strong> {weather_data.get('precipitation', 0):.1f} mm<br>
    <strong>🔢 Features Used:</strong> {ml_predictions['features_used']}
    </div>
    """, unsafe_allow_html=True)
    
    # Display ML predictions
    col1, col2 = st.columns(2)
    
    with col1:
        # Traffic Impact
        traffic_level = ml_predictions['traffic_level']
        traffic_labels = ["🚗 Light", "🚗🚗 Moderate", "🚗🚗🚗 Heavy", "🚗🚗🚗🚗 Severe"]
        st.markdown(f"""
        <div class="impact-card traffic-card">
            <h3>🚦 Traffic Congestion</h3>
            <div style="font-size: 2.5em; font-weight: bold; color: {'#10b981' if traffic_level==1 else '#3b82f6' if traffic_level==2 else '#f59e0b' if traffic_level==3 else '#ef4444'}">
                {traffic_labels[traffic_level-1]}
            </div>
            <p>Expected traffic level based on rain intensity</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Accident Probability
        accident_prob = ml_predictions['accident_prob']
        st.markdown(f"""
        <div class="impact-card accident-card">
            <h3>⚠️ Accident Risk</h3>
            <div style="font-size: 2.5em; font-weight: bold; color: {'#10b981' if accident_prob<20 else '#f59e0b' if accident_prob<40 else '#ef4444'}">
                {accident_prob:.1f}%
            </div>
            <progress value="{accident_prob}" max="100" style="width: 100%; height: 20px;"></progress>
            <p>Probability of road accidents</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # Air Quality
        air_quality = ml_predictions['air_quality']
        air_labels = ["🌿 Good", "🌿🌿 Fair", "🌿🌿🌿 Poor"]
        st.markdown(f"""
        <div class="impact-card environment-card">
            <h3>🌳 Air Quality</h3>
            <div style="font-size: 2.5em; font-weight: bold; color: {'#10b981' if air_quality==1 else '#3b82f6' if air_quality==2 else '#ef4444'}">
                {air_labels[air_quality-1]}
            </div>
            <p>Rain helps clean the air</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Transport Delay
        transport_delay = ml_predictions['transport_delay']
        st.markdown(f"""
        <div class="impact-card transport-card">
            <h3>🚌 Transport Delay</h3>
            <div style="font-size: 2.5em; font-weight: bold; color: {'#10b981' if transport_delay<15 else '#f59e0b' if transport_delay<30 else '#ef4444'}">
                {transport_delay:.0f} min
            </div>
            <p>Expected additional travel time</p>
        </div>
        """, unsafe_allow_html=True)
        
    
    # Flood Risk
    st.markdown("### 🌊 Flood Risk Analysis")
    flood_risk = ml_predictions['flood_risk']
    flood_labels = ["🟢 Low", "🟡 Medium", "🔴 High"]
    
    col_flood1, col_flood2, col_flood3 = st.columns(3)
    with col_flood1:
        st.markdown(f"""
        <div class="impact-card {'impact-low' if flood_risk==0 else ''} flood-card">
            <h4>Low Risk</h4>
            <p>Minimal flooding expected</p>
            {'✅' if flood_risk==0 else ''}
        </div>
        """, unsafe_allow_html=True)
    
    with col_flood2:
        st.markdown(f"""
        <div class="impact-card {'impact-medium' if flood_risk==1 else ''} flood-card">
            <h4>Medium Risk</h4>
            <p>Localized flooding possible</p>
            {'✅' if flood_risk==1 else ''}
        </div>
        """, unsafe_allow_html=True)
    
    with col_flood3:
        st.markdown(f"""
        <div class="impact-card {'impact-high' if flood_risk==2 else ''} flood-card">
            <h4>High Risk</h4>
            <p>Significant flooding expected</p>
            {'✅' if flood_risk==2 else ''}
        </div>
        """, unsafe_allow_html=True)
    
    # Display recommendations
    st.markdown("### 💡 Intelligent Recommendations")
    for idx, recommendation in enumerate(recommendations[:6]):
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #e0f2fe, #bae6fd); border: 2px solid #0ea5e9; border-radius: 12px; padding: 15px; margin: 10px 0;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.2em;">✅</span>
                <span>{recommendation}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    # WEATHER MAP TAB
    st.markdown('<div class="intelligent-system-header">🗺️ Interactive Weather Map</div>', unsafe_allow_html=True)
    
    # Prepare layers for map
    layers = []
    if show_precip: 
        layers.append("precipitation")
    if show_clouds: 
        layers.append("clouds")
    if show_temp: 
        layers.append("temperature")
    
    # Create and display the map
    try:
        st.markdown("### 📍 Interactive Map with Weather Layers")
        st.info(f"Showing map for: {current['name']} (Lat: {current['lat']:.4f}, Lon: {current['lon']:.4f})")
        
        # Create the map
        advanced_map = create_advanced_map(current['lat'], current['lon'], map_type, layers)
        
        # Display the map
        folium_static(advanced_map, width=800, height=600)
        
        # Map information
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 15px; border-radius: 10px; margin-top: 15px;">
        <strong>🌧️ Map Information:</strong><br>
        • <strong>Base Map:</strong> {map_type}<br>
        • <strong>Active Layers:</strong> {', '.join(layers) if layers else 'None'}<br>
        • <strong>Location:</strong> {current['name']}<br>
        • <strong>Coordinates:</strong> {current['lat']:.4f}°N, {current['lon']:.4f}°E
        </div>
        """, unsafe_allow_html=True)
        
    except Exception as e:
        st.error(f"Error creating map: {str(e)}")
        st.info("Map layers might not be available. Showing basic map...")
        
        # Fallback to basic map
        try:
            basic_map = folium.Map(
                location=[current['lat'], current['lon']],
                zoom_start=10
            )
            folium.Marker(
                [current['lat'], current['lon']],
                popup=f"<b>{current['name']}</b>",
                tooltip="Click for details"
            ).add_to(basic_map)
            folium_static(basic_map, width=800, height=600)
        except:
            st.warning("Unable to display map. Please check your internet connection.")

with tab3:
    # CURRENT WEATHER TAB
    st.markdown('<div class="intelligent-system-header">📊 Current Weather Details</div>', unsafe_allow_html=True)
    
    st.markdown(f"### 🌤️ Current Weather for {current['name']}")
    
    # Current condition with icon
    condition = weather_data.get('condition', '')
    condition_icons = {
        'Clear': '☀️', 'Sunny': '☀️', 'Partly': '⛅',
        'Cloudy': '☁️', 'Overcast': '☁️', 'Rain': '🌧️',
        'Snow': '❄️', 'Thunderstorm': '⛈️', 'Drizzle': '🌦️',
        'Fog': '🌫️', 'Mist': '🌫️', 'Haze': '🌫️'
    }
    
    icon = '🌤️'
    if condition:
        condition_lower = condition.lower()
        if any(word in condition_lower for word in ['clear', 'sunny']):
            icon = '☀️'
        elif any(word in condition_lower for word in ['partly', 'partially']):
            icon = '⛅'
        elif any(word in condition_lower for word in ['cloud', 'overcast']):
            icon = '☁️'
        elif any(word in condition_lower for word in ['rain', 'drizzle', 'shower']):
            icon = '🌧️'
        elif any(word in condition_lower for word in ['snow', 'blizzard', 'ice']):
            icon = '❄️'
        elif any(word in condition_lower for word in ['thunder', 'storm', 'lightning']):
            icon = '⛈️'
        elif any(word in condition_lower for word in ['fog', 'mist', 'haze']):
            icon = '🌫️'
    
    # Display condition
    col_cond1, col_cond2 = st.columns([1, 3])
    with col_cond1:
        st.markdown(f"<div style='font-size: 4em; text-align: center;'>{icon}</div>", unsafe_allow_html=True)
    with col_cond2:
        st.markdown(f"<h2 style='margin-top: 20px;'>{condition if condition else 'Weather data loading...'}</h2>", unsafe_allow_html=True)
    
    # Weather metrics in grid
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Temperature", f"{weather_data.get('temperature', 20):.1f}°C")
        st.metric("Feels Like", f"{weather_data.get('feels_like', 20):.1f}°C")
    
    with col2:
        st.metric("Humidity", f"{weather_data.get('humidity', 50):.0f}%")
        st.metric("Pressure", f"{weather_data.get('pressure', 1013):.0f} hPa")
    
    with col3:
        st.metric("Wind Speed", f"{weather_data.get('wind_speed', 0):.1f} km/h")
        st.metric("Wind Direction", get_wind_direction(weather_data.get('wind_direction', 0)))
    
    with col4:
        st.metric("Visibility", f"{weather_data.get('visibility', 10):.1f} km")
        st.metric("UV Index", f"{weather_data.get('uv_index', 0):.1f}")
    
    # Additional details
    st.markdown("---")
    st.markdown("#### 📋 Additional Weather Parameters")
    
    details_col1, details_col2 = st.columns(2)
    
    with details_col1:
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 15px; border-radius: 10px; margin-bottom: 15px;">
        <strong>🌧️ Precipitation</strong><br>
        Amount: {weather_data.get('precipitation', 0):.1f} mm<br>
        Cloud Cover: {weather_data.get('cloud_cover', 0):.0f}%
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 15px; border-radius: 10px;">
        <strong>💨 Wind Details</strong><br>
        Gust Speed: {weather_data.get('gust_speed', 0):.1f} km/h
        </div>
        """, unsafe_allow_html=True)
    
    with details_col2:
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 15px; border-radius: 10px; margin-bottom: 15px;">
        <strong>📍 Location Information</strong><br>
        Latitude: {weather_data.get('latitude', 0):.4f}<br>
        Longitude: {weather_data.get('longitude', 0):.4f}
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 15px; border-radius: 10px;">
        <strong>📡 Data Sources</strong><br>
        Sources Used: {', '.join(weather_data.get('sources_used', ['Default']))}<br>
        Last Updated: {weather_data.get('last_updated', 'N/A')}
        </div>
        """, unsafe_allow_html=True)

with tab4:
    # FORECAST DETAILS TAB
    st.markdown('<div class="intelligent-system-header">📈 Weather Forecast Details</div>', unsafe_allow_html=True)
    
    # Get forecast data
    daily_forecast = get_detailed_forecast(current['lat'], current['lon'])
    hourly_forecast = get_hourly_forecast(current['lat'], current['lon'])
    
    if daily_forecast:
        st.markdown(f"### 📅 3-Day Forecast for {current['name']}")
        
        # Display 3-day forecast
        forecast_cols = st.columns(3)
        for idx, day in enumerate(daily_forecast):
            with forecast_cols[idx]:
                st.markdown('<div class="forecast-day">', unsafe_allow_html=True)
                
                # Day header
                st.markdown(f"**{day['date']}**")
                st.markdown(f"*{day['day_name']}*")
                
                # Condition icon
                condition_icons = {
                    'Clear': '☀️', 'Sunny': '☀️', 'Partly': '⛅',
                    'Cloudy': '☁️', 'Overcast': '☁️', 'Rain': '🌧️',
                    'Snow': '❄️', 'Thunderstorm': '⛈️', 'Drizzle': '🌦️',
                    'Fog': '🌫️'
                }
                
                icon = '🌤️'
                condition_lower = day['condition'].lower()
                if any(word in condition_lower for word in ['clear', 'sunny']):
                    icon = '☀️'
                elif any(word in condition_lower for word in ['partly']):
                    icon = '⛅'
                elif any(word in condition_lower for word in ['cloud', 'overcast']):
                    icon = '☁️'
                elif any(word in condition_lower for word in ['rain', 'drizzle', 'shower']):
                    icon = '🌧️'
                elif any(word in condition_lower for word in ['snow']):
                    icon = '❄️'
                elif any(word in condition_lower for word in ['thunder', 'storm']):
                    icon = '⛈️'
                elif any(word in condition_lower for word in ['fog']):
                    icon = '🌫️'
                
                st.markdown(f'<div style="font-size: 3em; text-align: center;">{icon}</div>', unsafe_allow_html=True)
                st.markdown(f"**{day['condition']}**")
                
                # Temperature
                col_temp1, col_temp2 = st.columns(2)
                with col_temp1:
                    st.metric("High", f"{day['temp_max']:.1f}°C", delta=None)
                with col_temp2:
                    st.metric("Low", f"{day['temp_min']:.1f}°C", delta=None)
                
                # Precipitation
                if day['precipitation'] > 0:
                    st.metric("Rain", f"{day['precipitation']:.1f}mm", f"{day['precip_chance']}% chance")
                else:
                    st.metric("Rain Chance", f"{day['precip_chance']}%")
                
                # Additional info
                st.markdown("---")
                st.markdown(f"**Wind:** {day['wind_speed']:.1f} km/h")
                st.markdown(f"**Direction:** {get_wind_direction(day['wind_direction'])}")
                st.markdown(f"**UV Index:** {day['uv_index']:.1f}")
                st.markdown(f"**Sunrise:** {day['sunrise']}")
                st.markdown(f"**Sunset:** {day['sunset']}")
                
                # Alert indicator
                if day.get('has_wind_alert', False):
                    st.warning("💨 Wind Alert")
                
                st.markdown('</div>', unsafe_allow_html=True)
        
        # Hourly Forecast
        if hourly_forecast and show_hourly:
            st.markdown("### 🕒 Hourly Forecast (Next 24 Hours)")
            
            # Create hourly forecast display
            hours_per_row = 6
            num_hours = len(hourly_forecast)
            
            for i in range(0, num_hours, hours_per_row):
                hour_cols = st.columns(hours_per_row)
                for j in range(hours_per_row):
                    if i + j < num_hours:
                        hour = hourly_forecast[i + j]
                        with hour_cols[j]:
                            st.markdown(f"""
                            <div class="hourly-item">
                                <strong>{hour['time']}</strong><br>
                                <div style="font-size: 1.5em;">{hour['temperature']:.1f}°C</div>
                                <div>💧 {hour['precip_chance']}%</div>
                                <div>💨 {hour['wind_speed']:.1f} km/h</div>
                            </div>
                            """, unsafe_allow_html=True)
            
            # Detailed hourly table
            if st.checkbox("Show detailed hourly table"):
                hourly_df_data = []
                for hour in hourly_forecast:
                    hourly_df_data.append({
                        "Time": hour['time'],
                        "Temp (°C)": f"{hour['temperature']:.1f}",
                        "Condition": hour['condition'],
                        "Rain Chance": f"{hour['precip_chance']}%",
                        "Rain (mm)": f"{hour['precipitation']:.1f}",
                        "Wind (km/h)": f"{hour['wind_speed']:.1f}",
                        "Clouds": f"{hour['cloud_cover']}%"
                    })
                
                hourly_df = pd.DataFrame(hourly_df_data)
                st.dataframe(hourly_df, use_container_width=True, hide_index=True)
    
    else:
        st.warning("Unable to load forecast data. Please try again later.")

with tab5:
    # ADVANCED ANALYTICS TAB
    st.markdown('<div class="intelligent-system-header">🚨 Advanced Analytics</div>', unsafe_allow_html=True)
    
    # System Overview
    col_sys1, col_sys2 = st.columns(2)
    
    with col_sys1:
        st.markdown("### 📊 System Performance")
        
        performance_data = {
            "Weather Sources": len(weather_data.get('sources_used', [])),
            "ML Models": 5,
            "Traffic Patterns": len(traffic_patterns.get('patterns_active', [])),
            "Alert Types": len(risk_analysis.get('alerts', [])),
            "Recommendations": len(recommendations),
            "ML Features": ml_predictions['features_used']
        }
        
        for key, value in performance_data.items():
            st.metric(key, value)
    
    with col_sys2:
        st.markdown("### 🔍 Data Quality")
        
        quality_metrics = {
            "Weather Accuracy": "High" if len(weather_data.get('sources_used', [])) >= 2 else "Medium",
            "ML Confidence": f"{(100 - ml_predictions.get('accident_prob', 0)/2):.1f}%",
            "Update Frequency": "Real-time",
            "Data Sources": "Multiple APIs",
            "Pattern Detection": "Active" if traffic_patterns.get('patterns_active') else "Normal"
        }
        
        for key, value in quality_metrics.items():
            st.metric(key, value)
    
    # Traffic Pattern Analysis
    st.markdown("### 🚦 Traffic Pattern Analysis")
    
    pattern_col1, pattern_col2 = st.columns(2)
    
    with pattern_col1:
        st.markdown("#### 🕒 Time-Based Patterns")
        st.info(f"**Current Hour:** {analysis_hour:02d}:{analysis_minute:02d}")
        st.info(f"**Day Type:** {'Weekend' if traffic_patterns['is_weekend'] else 'Weekday'}")
        st.info(f"**Rush Hour:** {'Yes' if traffic_patterns['is_rush_hour'] else 'No'}")
        st.info(f"**Traffic Multiplier:** {traffic_patterns['pattern_multiplier']:.2f}x")
    
    with pattern_col2:
        st.markdown("#### 🌧️ Weather Impact")
        st.info(f"**Rain Intensity:** {weather_data.get('precipitation', 0):.1f} mm")
        st.info(f"**Wind Speed:** {weather_data.get('wind_speed', 0):.1f} km/h")
        st.info(f"**Visibility:** {weather_data.get('visibility', 10):.1f} km")
        st.info(f"**Weather Impact:** {traffic_patterns['weather_impact']['description'] or 'Normal'}")
    
    # Display Traffic Patterns
    if traffic_patterns['patterns_active']:
        st.markdown("#### 🔄 Active Traffic Patterns")
        patterns_html = ""
        for pattern in traffic_patterns['patterns_active']:
            patterns_html += f'<span style="background: #8b5cf6; color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.9em; margin-right: 8px; margin-bottom: 8px; display: inline-block;">{pattern}</span>'
        
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 15px; border-radius: 10px; margin-top: 10px;">
        {patterns_html}
        </div>
        """, unsafe_allow_html=True)

# ============================================
# TAB 6: RAINFALL-TRAFFIC CORRELATION (IN ENGLISH)
# ============================================

with tab6:
    st.markdown('<div class="intelligent-system-header">🌧️🚗 Rainfall-Traffic Correlation Analysis</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ### 📊 Relationship Between Rainfall Prediction and Traffic Management
    
    This dashboard shows **how rainfall directly affects traffic flow** and provides **valuable insights** for making smart decisions.
    """)
    
    # Section 1: Correlation Chart
    st.markdown("#### 📈 Correlation Chart")
    try:
        fig = create_correlation_chart()
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        **📊 Chart Interpretation:**
        - **Blue Line:** Traffic congestion level (1-5)
        - **Red Line:** Accident risk (%)
        - **Orange Line:** Travel delay (minutes)
        
        **🔍 Key Insight:** As rainfall increases, all indicators rise significantly!
        """)
    except Exception as e:
        st.info("📊 Loading chart...")
        st.error(f"Chart loading error: {str(e)}")
    
    # Section 2: Impact Table
    st.markdown("#### 📋 Rainfall Impact on Traffic Table")
    
    correlation_data = pd.DataFrame({
        '🌧️ Rainfall (mm)': ['0-5', '5-15', '15-25', '25+', '35+'],
        '🚗 Traffic Level': ['Normal (1-2)', 'Moderate (2-3)', 'Heavy (3-4)', 'Severe (4-5)', 'Extreme (5)'],
        '⚠️ Accident Risk': ['Low (5-20%)', 'Medium (20-40%)', 'High (40-60%)', 'Very High (60-80%)', 'Extreme (80-100%)'],
        '⏰ Delay (min)': ['0-10', '10-25', '25-45', '45-70', '70+'],
        '🎯 Recommendation': [
            '🚗 Normal driving',
            '🚗 Reduce speed by 10%',
            '🚗 Reduce speed by 20%, increase following distance',
            '⛔ Avoid non-essential driving',
            '🚨 Avoid travel completely'
        ]
    })
    
    st.dataframe(correlation_data, use_container_width=True, hide_index=True)
    
    # Section 3: Current Situation Analysis
    st.markdown("#### 📱 Current Situation Analysis")
    
    # Get current weather data
    current_rainfall = weather_data.get('precipitation', 0)
    current_traffic = ml_predictions.get('traffic_level', 1)
    current_accident_risk = ml_predictions.get('accident_prob', 0)
    
    col_current1, col_current2, col_current3 = st.columns(3)
    
    with col_current1:
        st.metric("🌧️ Current Rainfall", f"{current_rainfall:.1f} mm")
    
    with col_current2:
        st.metric("🚗 Expected Traffic", f"Level {current_traffic}/5")
    
    with col_current3:
        st.metric("⚠️ Accident Risk", f"{current_accident_risk:.1f}%")
    
    # Section 4: Relationship Analysis
    st.markdown("#### 🔍 Current Relationship Analysis")
    
    if current_rainfall < 5:
        st.success("""
        **✅ Weak Relationship** 
        Light rain (less than 5mm) doesn't significantly affect traffic flow.
        Conditions are almost normal.
        """)
    elif current_rainfall < 15:
        st.warning("""
        **⚠️ Moderate Relationship** 
        Moderate rain (5-15mm) noticeably increases congestion.
        Accident risk begins to rise.
        """)
    elif current_rainfall < 25:
        st.error("""
        **🚨 Strong Relationship** 
        Heavy rain (15-25mm) causes severe congestion.
        Accident risk is very high.
        """)
    else:
        st.error("""
        **🔥 Extreme Relationship** 
        Torrential rain (more than 25mm) = catastrophic traffic.
        Avoid travel if possible.
        """)
    
    # Section 5: Practical Recommendations
    st.markdown("#### 💡 Practical Recommendations Based on Relationship")
    
    if current_rainfall > 20 and current_traffic >= 4:
        st.error("""
        **🚨 Traffic Emergency:**
        - ⛔ **Avoid travel completely** if possible
        - 📱 **Notify work/school** about delays
        - 🏠 **Stay in a safe place** until conditions improve
        - 📞 **Keep emergency numbers** ready
        """)
    elif current_rainfall > 10:
        st.warning("""
        **⚠️ High Caution Required:**
        - 🚗 **Reduce speed by 30%** at least
        - 📏 **Increase following distance** with vehicles ahead
        - 💡 **Use headlights** even during daytime
        - 🕒 **Add 50%** to expected travel time
        - 📱 **Avoid phone use** while driving
        """)
    elif current_rainfall > 5:
        st.info("""
        **🔔 Alert:**
        - 🚗 **Reduce speed by 15%**
        - 👀 **Stay extra alert** on the road
        - 🕒 **Add 25%** to travel time
        - 🌧️ **Ensure windshield wipers** are working
        """)
    else:
        st.success("""
        **✅ Good Conditions:**
        - 🚗 **Normal driving**
        - 👁️ **Maintain focus** as usual
        - ⏰ **Normal travel time**
        - ☀️ **Enjoy safe driving**
        """)
    
    # Section 6: Facts & Statistics
    st.markdown("#### 📚 Important Facts & Statistics")
    
    with st.expander("👁️ Show Facts & Statistics"):
        facts = [
            "📊 **Every 10mm of rain** increases travel time by **25%** in urban areas",
            "⚠️ **Accident risks** increase by **300%** during heavy rain compared to dry weather",
            "🚗 **Braking distance required** doubles on wet roads",
            "⏰ **Rush hour + rain** = worst traffic congestion scenarios",
            "🌉 **Bridges and slopes** are 40% more dangerous during rain",
            "🚌 **Public transport** delays increase by 15-30 minutes on average",
            "🛣️ **Highways** are more affected by rain than local roads",
            "🌃 **Night driving with rain** increases accidents by 5 times"
        ]
        
        for fact in facts:
            st.markdown(f"• {fact}")
    
    # Section 7: Advanced Analysis Tools
    with st.expander("🔧 Advanced Analysis Tools"):
        st.markdown("##### 🧮 Trip Impact Calculator")
        
        col_calc1, col_calc2 = st.columns(2)
        
        with col_calc1:
            trip_distance = st.slider("Trip Distance (km)", 1, 100, 20)
            normal_speed = st.slider("Normal Speed (km/h)", 30, 120, 60)
        
        with col_calc2:
            rain_intensity = st.slider("Expected Rain Intensity (mm)", 0, 50, int(current_rainfall))
            road_type = st.selectbox("Road Type", ["Highway", "Main Road", "Local Road"])
        
        # Calculate impact
        if rain_intensity == 0:
            delay_factor = 1.0
            speed_reduction = 0
        elif rain_intensity < 10:
            delay_factor = 1.25
            speed_reduction = 15
        elif rain_intensity < 20:
            delay_factor = 1.5
            speed_reduction = 25
        else:
            delay_factor = 2.0
            speed_reduction = 40
        
        # Adjust based on road type
        if road_type == "Local Road":
            delay_factor *= 1.3
        elif road_type == "Main Road":
            delay_factor *= 1.1
        
        normal_time = trip_distance / normal_speed * 60  # minutes
        rain_time = normal_time * delay_factor
        extra_time = rain_time - normal_time
        rain_speed = normal_speed * (1 - speed_reduction/100)
        
        st.markdown(f"""
        **📊 Calculation Results:**
        
        | Item | Value |
        |------|-------|
        | ⏰ **Normal Time** | {normal_time:.0f} minutes |
        | 🌧️ **Time with Rain** | {rain_time:.0f} minutes |
        | ⏳ **Extra Time** | **+{extra_time:.0f} minutes** |
        | 🚗 **Safe Speed** | {rain_speed:.0f} km/h |
        | 📊 **Delay Factor** | {delay_factor:.2f}x |
        
        **💡 Tips for this trip:**
        1. Leave **{extra_time:.0f} minutes** earlier than usual
        2. Drive at maximum speed of **{rain_speed:.0f} km/h**
        3. Take breaks if it's a long trip
        """)
    
    # Section 8: Relationship Summary
    st.markdown("---")
    st.markdown("#### 🎯 Rainfall-Traffic Relationship Summary")
    
    col_summary1, col_summary2 = st.columns(2)
    
    with col_summary1:
        st.markdown("""
        **🌧️ Rainfall Impact on:**
        - ✅ **Traffic Congestion:** Increases directly
        - ✅ **Accident Risk:** Rises sharply
        - ✅ **Travel Time:** Lengthens significantly
        - ✅ **Driving Quality:** Requires more focus
        """)
    
    with col_summary2:
        st.markdown("""
        **🚗 Smart Traffic Management:**
        - ✅ **Early Prediction:** Plan before rainfall
        - ✅ **Adaptation:** Adjust speed and driving style
        - ✅ **Effective Communication:** Share information
        - ✅ **Decision Making:** Choose optimal time and route
        """)
    
    st.success("""
    **🎯 Summary:** The relationship between rainfall and traffic is **strong and direct**. 
    Understanding this relationship allows for **early prediction, smart adaptation, and safe driving**.
    Use this information to make **intelligent decisions** that protect you and others on the road.
    """)

# ============================================
# FOOTER
# ============================================

st.markdown("---")
st.markdown(
    f"<div style='text-align: center; color: #718096; font-size: 0.9em; padding: 20px;'>"
    f"<strong>🌧️ Intelligent Alert System for Rainfall</strong><br>"
    f"Powered by Machine Learning & Real-time Weather Data • "
    f"Alerts: {risk_analysis['alert_count']} • Risk Level: {risk_analysis['risk_level']}<br>"
    f"Updated: {datetime.now().strftime('%H:%M:%S')} • Sources: {', '.join(weather_data.get('sources_used', ['Default']))}"
    f"</div>",
    unsafe_allow_html=True
)

# ============================================
# RUN APPLICATION
# ============================================
if __name__ == "__main__":
    pass