from flask import Flask, jsonify, request
from flask_cors import CORS
import pickle
import os
import math
from aqi_service import AQIInterpolator
from simple_router import SimplePollutionRouter

app = Flask(__name__)
CORS(app)

# Global variables
graph = None
interpolator = None
router = None
data_source = "real"  # Production: Always use real WAQI data

def initialize_system():
    """Initialize system with REAL WAQI AQI data"""
    global graph, interpolator, router, data_source
    
    print("Initializing Kolkata AQI Routing System with REAL WAQI data...")
    
    # Load network
    try:
        with open('kolkata_road_network.pkl', 'rb') as f:
            graph = pickle.load(f)
        print(f"Loaded network: {len(graph.nodes)} nodes")
    except FileNotFoundError:
        print("Network not found. Run basic_network.py first!")
        return False
    
    # Initialize AQI service with real WAQI data
    try:
        print("Initializing AQI service with real WAQI data...")
        interpolator = AQIInterpolator()
        
        # Show station info
        station_info = interpolator.get_station_info()
        print(f"Using {station_info['total_stations']} REAL AQI stations from WAQI")
        print(f"AQI range: {station_info['aqi_range'][0]:.1f} - {station_info['aqi_range'][1]:.1f}")
        print(f"Average AQI: {station_info['average_aqi']:.1f}")
        
    except Exception as e:
        print(f"✗ Failed to initialize AQI service: {e}")
        print("ERROR: Cannot start server without real WAQI data")
        print("Please check:")
        print("  1. WAQI token is set in waqi_token.txt or WAQI_TOKEN environment variable")
        print("  2. Internet connection is available")
        print("  3. WAQI API is accessible")
        return False
    
    # Initialize router
    router = SimplePollutionRouter(graph, interpolator)
    
    print("✓ System initialized successfully with REAL WAQI data!")
    return True
 
@app.route('/')
def home():
    return f"Kolkata AQI Routing - {data_source.upper()} Data Version"
 
def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points in kilometers using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    lon1_rad = math.radians(lon1)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

@app.route('/stations')
def get_stations():
    """Get REAL AQI stations from WAQI, optionally filtered by radius"""
    if not interpolator:
        return jsonify({'error': 'System not initialized'}), 500
    
    try:
        station_info = interpolator.get_station_info()
        stations = station_info['stations']
        
        # Get optional filtering parameters
        center_lat = request.args.get('center_lat', type=float)
        center_lon = request.args.get('center_lon', type=float)
        radius_km = request.args.get('radius_km', 10, type=float)
        max_stations = request.args.get('max_stations', 30, type=int)
        
        # Filter by radius if center coordinates provided
        if center_lat is not None and center_lon is not None:
            filtered_stations = []
            for station in stations:
                distance = haversine_distance(
                    center_lat, center_lon,
                    station['lat'], station['lon']
                )
                if distance <= radius_km:
                    filtered_stations.append({
                        **station,
                        'distance_km': round(distance, 2)
                    })
            
            # Sort by distance and limit to max_stations
            filtered_stations.sort(key=lambda x: x['distance_km'])
            stations = filtered_stations[:max_stations]
        
        return jsonify({
            'stations': stations,
            'total_stations': len(stations),
            'aqi_range': station_info['aqi_range'],
            'average_aqi': station_info['average_aqi'],
            'data_source': 'real',
            'filtered': center_lat is not None and center_lon is not None,
            'filter_params': {
                'center_lat': center_lat,
                'center_lon': center_lon,
                'radius_km': radius_km,
                'max_stations': max_stations
            } if center_lat is not None else None
        })
    except Exception as e:
        return jsonify({'error': f'Failed to get stations: {str(e)}'}), 500

@app.route('/routes/clean')
def get_clean_route():
    """Get cleanest route between two points using REAL WAQI data"""
    try:
        start_lat = float(request.args.get('start_lat'))
        start_lon = float(request.args.get('start_lon'))
        end_lat = float(request.args.get('end_lat'))
        end_lon = float(request.args.get('end_lon'))
        pollution_factor = float(request.args.get('pollution_factor', 2.0))
        
        # Update pollution factor
        router.pollution_factor = pollution_factor
        
        # Find routes
        clean_path = router.find_cleanest_path(start_lat, start_lon, end_lat, end_lon)
        fast_path = router.find_fastest_path(start_lat, start_lon, end_lat, end_lon)
        
        if not clean_path or not fast_path:
            return jsonify({'error': 'No route found'}), 404
        
        # Convert paths to coordinates with AQI values
        def path_to_coords_with_aqi(path):
            waypoints = []
            for node in path:
                node_data = graph.nodes[node]
                lat = node_data['y']
                lon = node_data['x']
                aqi = interpolator.get_aqi_at_point(lat, lon)
                waypoints.append({
                    'lat': lat,
                    'lon': lon,
                    'aqi': aqi
                })
            return waypoints
        
        # Analyze routes
        clean_analysis = router.analyze_path_pollution(clean_path)
        fast_analysis = router.analyze_path_pollution(fast_path)
        
        # Get clean route waypoints with AQI
        clean_waypoints = path_to_coords_with_aqi(clean_path)
        
        # Include AQI details in fast route analysis for frontend display
        fast_analysis_filtered = {
            'total_distance_km': fast_analysis['total_distance_km'],
            'total_travel_time_min': fast_analysis['total_travel_time_min'],
            'average_aqi': fast_analysis.get('average_aqi', 0),
            'max_aqi': fast_analysis.get('max_aqi', 0),
            'min_aqi': fast_analysis.get('min_aqi', 0),
            'pollution_exposure': fast_analysis.get('pollution_exposure', 0),
            'aqi_samples': fast_analysis.get('aqi_samples', 0)
        }
        
        return jsonify({
            'clean_route': {
                'waypoints': clean_waypoints,
                'node_count': len(clean_path),
                'analysis': clean_analysis
            },
            'fast_route': {
                'coordinates': [[graph.nodes[node]['y'], graph.nodes[node]['x']] for node in fast_path],
                'node_count': len(fast_path),
                'analysis': fast_analysis_filtered
            },
            'comparison': {
                'distance_increase_percent': (
                    (clean_analysis['total_distance_km'] - fast_analysis['total_distance_km']) 
                    / fast_analysis['total_distance_km'] * 100
                ),
                'aqi_improvement': (
                    fast_analysis['average_aqi'] - clean_analysis['average_aqi']
                ) if 'average_aqi' in fast_analysis else 0
            },
            'status': 'success',
            'data_source': 'real'
        })
        
    except Exception as e:
        print(f"Error calculating route: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/test')
def test_system():
    """Test system with sample coordinates"""
    # Test route: Howrah to Salt Lake (using real data)
    return get_clean_route()

if __name__ == '__main__':
    if initialize_system():
        print("\nStarting REAL WAQI Data API server on http://localhost:5002")
        print("=" * 60)
        print("Test endpoints:")
        print("  http://localhost:5002/")
        print("  http://localhost:5002/stations")
        print("  http://localhost:5002/test")
        print("  http://localhost:5002/routes/clean?start_lat=22.5750&start_lon=88.3500&end_lat=22.5800&end_lon=88.3800")
        print("=" * 60)
        print("✓ Using REAL WAQI AQI data only")
        print("✓ No dummy data fallback")
        print("=" * 60)
        
        app.run(debug=True, host='0.0.0.0', port=5002)
    else:
        print("\n✗ Failed to initialize system")
        print("Cannot start server without real WAQI data")
        exit(1)
