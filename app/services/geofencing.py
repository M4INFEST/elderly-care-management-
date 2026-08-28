"""
CareCompanion Geofencing & Location Safety Service
Calculates Haversine distance between current patient GPS coordinates and safe home boundary.
"""
import math


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculates distance between two lat/lng points in meters.
    """
    R = 6371000  # Radius of Earth in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def check_geofence_status(current_lat: float, current_lng: float, center_lat: float, center_lng: float, radius_meters: float) -> dict:
    distance = haversine_distance(current_lat, current_lng, center_lat, center_lng)
    is_inside = distance <= radius_meters

    return {
        'distance_meters': round(distance, 1),
        'radius_meters': radius_meters,
        'is_inside': is_inside,
        'status': 'Safe at Home' if is_inside else 'Outside Safe Zone'
    }
