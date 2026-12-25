SENSORS = {
    "ThermoNode": {
        "temperature": ("float", -50.0, 60.0),
        "humidity": ("float", 0.0, 100.0),
        "dew_point": ("float", -50.0, 60.0),
        "pressure": ("float", 800.0, 1100.0),
    },
    "WindSense": {
        "wind_speed": ("float", 0.0, 50.0),
        "wind_gust": ("float", 0.0, 70.0),
        "wind_direction": ("int", 0, 359),
        "turbulence": ("float", 0.0, 1.0),
    },
    "RainDetect": {
        "rainfall": ("float", 0.0, 500.0),
        "soil_moisture": ("float", 0.0, 100.0),
        "flood_risk": ("int", 0, 3),
        "rain_duration": ("int", 0, 60),
    },
    "AirQuality": {
        "co2": ("int", 300, 5000),
        "ozone": ("float", 0.0, 500.0),
        "air_quality_index": ("int", 0, 500),
    }
}

REGISTER = "REGISTER"
REGISTER_ACK = "REGISTER_ACK"
DATA = "DATA"
REJECT = "REJECT"
ACK = "ACK"