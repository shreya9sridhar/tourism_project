import requests

# 🌦️ CHILD AGENT 1: Weather Agent
def get_weather(lat, lon):
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,precipitation",
        }
        response = requests.get(url, params=params)
        data = response.json()

        temp = data["current"]["temperature_2m"]
        rain_chance = data["current"]["precipitation"]

        return f"It’s currently {temp}°C with a rain chance of {rain_chance}%."

    except:
        return "Weather data unavailable right now 💔"


# 🗺️ CHILD AGENT 2: Places Agent (using Overpass API)
def get_places(lat, lon):
    try:
        query = f"""
        [out:json];
        (
          node["tourism"="attraction"](around:5000,{lat},{lon});
          way["tourism"="attraction"](around:5000,{lat},{lon});
          relation["tourism"="attraction"](around:5000,{lat},{lon});
        );
        out center;
        """

        response = requests.post("https://overpass-api.de/api/interpreter", data=query)
        data = response.json()

        places = []
        for element in data["elements"]:
            if "tags" in element and "name" in element["tags"]:
                places.append(element["tags"]["name"])

        # Return only top 5
        return places[:5]

    except:
        return []


# 📍 GEOCODING USING NOMINATIM (convert place → lat/lon)
def get_coordinates(place_name):
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            "q": place_name,
            "format": "json",
            "limit": 1
        }

        response = requests.get(url, params=params, headers={"User-Agent": "TourismAgent/1.0"})
        data = response.json()

        if len(data) == 0:
            return None

        lat = float(data[0]["lat"])
        lon = float(data[0]["lon"])
        return lat, lon

    except:
        return None


# 🤖 PARENT AGENT — orchestrates everything
def tourism_agent(user_input):
    # Extract place from user input (simple version)
    words = user_input.split()
    place = words[-1].replace(",", "")

    coords = get_coordinates(place)
    if not coords:
        return f"I don't know if '{place}' exists 😭💔"

    lat, lon = coords

    weather_info = None
    places_info = None

    # If user asked about weather
    if "temperature" in user_input.lower() or "weather" in user_input.lower():
        weather_info = get_weather(lat, lon)

    # If user asked about places
    if "place" in user_input.lower() or "visit" in user_input.lower():
        places_info = get_places(lat, lon)

    # Generate final response
    reply = f"In {place} "

    if weather_info:
        reply += weather_info + " "

    if places_info is not None:
        if len(places_info) == 0:
            reply += "but I couldn't find tourist places 😭"
        else:
            reply += "and here are places you can visit:\n" + "\n".join(places_info)

    return reply



# 🏁 MAIN PROGRAM LOOP
if __name__ == "__main__":
    print("🌍 Tourism AI Agent Ready!")
    user_text = input("Where do you want to go? → ")
    output = tourism_agent(user_text)
    print("\n" + output)
