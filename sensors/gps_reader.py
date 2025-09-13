import time

def get_gps_data():
    """
    Return sample GPS data (static dummy values for now).
    Later you can update with real GPS serial logic.
    """
    # Example coordinates: Chennai, India
    lat = 13.0827
    lon = 80.2707
    timestamp = "12:34:56"
    date = "2025-08-28"

    return {
        "latitude": lat,
        "longitude": lon,
        "timestamp": timestamp,
        "date": date
    }

# For standalone testing
if __name__ == "__main__":
    print("Reading GPS data (dummy)...")
    while True:
        data = get_gps_data()
        print(data)
        time.sleep(1)
