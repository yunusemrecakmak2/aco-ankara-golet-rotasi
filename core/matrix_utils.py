import os
import json
import requests
import numpy as np
import googlemaps
from dotenv import load_dotenv

load_dotenv()

CACHE_FILE = "data/cache_data.json"

def get_locations_and_matrix(ponds_list, force_refresh=False):
    if not force_refresh and os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            cached = json.load(f)
            return cached["locations"], np.array(cached["distance_matrix"])

    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    gmaps = googlemaps.Client(key=api_key) if (api_key and api_key != "BURAYA_API_ANAHTARINI_YAZ") else None
    locations = []

    # 1. Adım: Google Maps Geocoding API'yi dene; yanıt vermezse kesin koordinat yedeğini kullan
    for pond in ponds_list:
        loc_found = None
        if gmaps:
            try:
                res = gmaps.geocode(pond["query"])
                if res:
                    geo = res[0]["geometry"]["location"]
                    loc_found = {
                        "name": pond["name"],
                        "lat": geo["lat"],
                        "lng": geo["lng"]
                    }
            except Exception:
                loc_found = None

        if not loc_found:
            loc_found = {
                "name": pond["name"],
                "lat": pond.get("lat", 39.9208),
                "lng": pond.get("lng", 32.8541)
            }

        locations.append(loc_found)

    # 2. Adım: OSRM Driving Table ile gerçek karayolu sürüş mesafesi matrisini (km) oluştur
    n = len(locations)
    coords_str = ";".join([f"{l['lng']},{l['lat']}" for l in locations])
    osrm_url = f"http://router.project-osrm.org/table/v1/driving/{coords_str}?annotations=distance"

    try:
        osrm_res = requests.get(osrm_url, timeout=10).json()
        if osrm_res.get("code") == "Ok":
            distance_matrix = np.array(osrm_res["distances"]) / 1000.0
        else:
            raise ValueError("OSRM yanıt vermedi")
    except Exception:
        # İnternet veya OSRM geçici olarak yavaşlarsa Haversine kuş uçuşu * 1.3 yol faktörü yedeği
        distance_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    lat1, lon1 = np.radians(locations[i]["lat"]), np.radians(locations[i]["lng"])
                    lat2, lon2 = np.radians(locations[j]["lat"]), np.radians(locations[j]["lng"])
                    dlat, dlon = lat2 - lat1, lon2 - lon1
                    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
                    distance_matrix[i][j] = 6371 * 2 * np.arcsin(np.sqrt(a)) * 1.3

    os.makedirs("data", exist_ok=True)
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "locations": locations,
            "distance_matrix": distance_matrix.tolist()
        }, f, ensure_ascii=False, indent=4)

    return locations, distance_matrix