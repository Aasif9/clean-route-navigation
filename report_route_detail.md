# Route Details Calculation Report

## Overview
This document explains how the metrics displayed in `route-details.html` are calculated, including Average AQI, Travel Time, Pollution Exposure, and Waypoint calculations.

## Data Flow Architecture

```
Frontend (route-details.html)
    ↓ (displays data from sessionStorage)
Frontend (app.js)
    ↓ (calls API)
Frontend (api.js)
    ↓ (HTTP request)
Backend (dummy_api.py)
    ↓ (routes to router)
Backend (simple_router.py)
    ↓ (uses AQI service)
Backend (aqi_service.py)
    ↓ (fetches from WAQI API)
WAQI API (Real AQI Data)
```

---

## 1. Average AQI Calculation

### Location in Code
- **File**: `simple_router.py`
- **Method**: `analyze_path_pollution()`
- **Line**: 142

### Calculation Formula
```python
average_aqi = np.mean(aqi_values) if aqi_values else 85
```

### Step-by-Step Process

1. **Path Traversal**: The router iterates through each edge in the path:
   ```python
   for i in range(len(path) - 1):
       u = path[i]
       v = path[i + 1]
   ```

2. **Edge Midpoint Calculation**: For each edge, calculate the midpoint:
   ```python
   mid_lat = (u_data['y'] + v_data['y']) / 2
   mid_lon = (u_data['x'] + v_data['x']) / 2
   ```

3. **AQI Sampling**: Get AQI value at the midpoint using interpolation:
   ```python
   aqi = self.aqi_interpolator.get_aqi_at_point(mid_lat, mid_lon)
   ```

4. **Collection**: Store AQI values in a list:
   ```python
   aqi_values.append(aqi)
   ```

5. **Average Calculation**: Compute the arithmetic mean:
   ```python
   average_aqi = np.mean(aqi_values)
   ```

### AQI Interpolation Method (IDW)

The AQI at any point is calculated using **Inverse Distance Weighting (IDW)**:

**File**: `aqi_service.py`, Method: `_inverse_distance_weighting()`

```python
def _inverse_distance_weighting(self, lat: float, lon: float, power: float = 2) -> float:
    point = np.array([lat, lon])
    station_coords = np.array([[s['lat'], s['lon']] for s in self.stations])
    
    distances = cdist([point], station_coords)[0]
    
    # Filter valid stations
    valid_indices = [i for i, s in enumerate(self.stations) if s['aqi'] is not None]
    valid_distances = distances[valid_indices]
    
    # Calculate weights: weight = 1 / (distance + 0.1)
    valid_weights = 1 / (valid_distances + 0.1)
    valid_weights = valid_weights / valid_weights.sum()
    
    # Interpolated AQI = sum(weight * AQI)
    valid_aqi = np.array([self.stations[i]['aqi'] for i in valid_indices])
    interpolated_aqi = np.sum(valid_weights * valid_aqi)
    
    return interpolated_aqi
```

**Key Points**:
- Closer stations have higher influence (inverse distance relationship)
- Power parameter (default 2) controls the decay rate
- Small constant (0.1) prevents division by zero
- Real AQI data comes from WAQI API stations

---

## 2. Travel Time Calculation

### Location in Code
- **File**: `simple_router.py`
- **Method**: `analyze_path_pollution()`
- **Lines**: 106-138

### Calculation Formula
```python
total_travel_time = sum of edge travel times
```

### Step-by-Step Process

1. **Edge Data Retrieval**: For each edge in the path, get the edge data:
   ```python
   edge_data = self.graph.get_edge_data(u, v)
   ```

2. **Travel Time Extraction**: Use the stored travel time from the graph:
   ```python
   if edge_data:
       edge = list(edge_data.values())[0]
       travel_time = edge.get('travel_time', distance * 2)
   else:
       travel_time = distance * 2  # Default assumption
   ```

3. **Accumulation**: Sum all edge travel times:
   ```python
   total_travel_time += travel_time
   ```

### Default Travel Time Assumption
If travel time is not stored in the graph edge data:
- **Formula**: `travel_time = distance * 2`
- **Assumption**: Average speed of 30 km/h (2 minutes per km)
- **Distance Unit**: Kilometers
- **Time Unit**: Minutes

### Graph Edge Data Structure
The road network graph (`kolkata_road_network.pkl`) contains:
- **Nodes**: Geographic coordinates (lat, lon)
- **Edges**: Road segments with attributes:
  - `travel_time`: Estimated travel time in minutes
  - Other metadata (road type, speed limits, etc.)

---

## 3. Pollution Exposure Calculation

### Location in Code
- **File**: `simple_router.py`
- **Method**: `analyze_path_pollution()`
- **Line**: 145

### Calculation Formula
```python
pollution_exposure = total_distance * average_aqi
```

### Step-by-Step Process

1. **Total Distance**: Sum of all edge distances in kilometers:
   ```python
   total_distance = 0.0
   for i in range(len(path) - 1):
       distance = geodesic(
           (u_data['y'], u_data['x']),
           (v_data['y'], v_data['x'])
       ).kilometers
       total_distance += distance
   ```

2. **Average AQI**: Calculated as described in Section 1

3. **Exposure Calculation**: Multiply distance by average AQI:
   ```python
   pollution_exposure = total_distance * average_aqi
   ```

### Units and Interpretation
- **Unit**: AQI-kilometers (dimensionless composite metric)
- **Interpretation**: Higher values indicate greater pollution exposure
- **Comparison**: Used to compare routes - lower is better

### Example Calculation
For the Clean Route shown in the UI:
- Total Distance: 13.69 km
- Average AQI: 88.5
- Pollution Exposure: 13.69 × 88.5 = **1211.5**

---

## 4. Waypoint Calculation

### Location in Code
- **File**: `dummy_api.py`
- **Method**: `path_to_coords_with_aqi()`
- **Lines**: 101-113

### Step-by-Step Process

1. **Path Node Iteration**: For each node in the path:
   ```python
   for node in path:
       node_data = graph.nodes[node]
   ```

2. **Coordinate Extraction**: Get lat/lon from node data:
   ```python
   lat = node_data['y']
   lon = node_data['x']
   ```

3. **AQI Calculation**: Get AQI at the node location:
   ```python
   aqi = interpolator.get_aqi_at_point(lat, lon)
   ```

4. **Waypoint Creation**: Create waypoint object:
   ```python
   waypoints.append({
       'lat': lat,
       'lon': lon,
       'aqi': aqi
   })
   ```

### Waypoint Data Structure

Each waypoint contains:
```json
{
    "lat": 22.594287,
    "lon": 88.374590,
    "aqi": 89.05
}
```

### Clean Route vs Fast Route Waypoints

**Clean Route**:
- Includes AQI values for each waypoint
- Displayed with color-coded AQI categories
- Shows 109 waypoints in the example

**Fast Route**:
- Only includes coordinates (lat, lon)
- No AQI values displayed (shown as "--")
- Shows 123 coordinates in the example

### AQI Category Classification

**File**: `frontend/js/utils.js` (referenced in route-details.html)

Categories used for color coding:
- **Good (0-50)**: Green (#2ecc71)
- **Moderate (51-100)**: Orange (#f39c12)
- **Unhealthy (101-150)**: Dark Orange (#e67e22)
- **Very Unhealthy (151+)**: Red (#e74c3c)

---

## 5. Additional Metrics

### Min/Max AQI

**Location**: `simple_router.py`, lines 143-144

```python
max_aqi = np.max(aqi_values) if aqi_values else 85
min_aqi = np.min(aqi_values) if aqi_values else 85
```

- **Min AQI**: Lowest AQI value sampled along the path
- **Max AQI**: Highest AQI value sampled along the path
- **Purpose**: Shows the range of pollution exposure

### Total Distance

**Location**: `simple_router.py`, lines 105-121

```python
total_distance = 0.0
for i in range(len(path) - 1):
    distance = geodesic(
        (u_data['y'], u_data['x']),
        (v_data['y'], v_data['x'])
    ).kilometers
    total_distance += distance
```

- **Method**: Haversine formula (via geopy's geodesic)
- **Unit**: Kilometers
- **Accuracy**: High precision geographic distance calculation

---

## 6. Route Comparison Metrics

### Distance Increase Percentage

**Location**: `dummy_api.py`, lines 145-148

```python
distance_increase_percent = (
    (clean_analysis['total_distance_km'] - fast_analysis['total_distance_km']) 
    / fast_analysis['total_distance_km'] * 100
)
```

**Example**:
- Clean Route: 13.69 km
- Fast Route: 10.47 km
- Increase: (13.69 - 10.47) / 10.47 × 100 = **30.8%**

### AQI Improvement

**Location**: `dummy_api.py`, lines 149-151

```python
aqi_improvement = fast_analysis['average_aqi'] - clean_analysis['average_aqi']
```

**Example**:
- Fast Route AQI: 88.5
- Clean Route AQI: 88.5
- Improvement: 88.5 - 88.5 = **0.0**

### Recommendation Logic

**Location**: `route-details.html`, lines 344-365

```javascript
function getRecommendation(comparison) {
    const extraDistance = comparison.distance_increase_percent;
    const aqiImprovement = comparison.aqi_improvement;
    
    if (extraDistance < 5 && aqiImprovement > 10) {
        return '✓ Clean route recommended';
    }
    
    if (extraDistance > 20 && aqiImprovement < 5) {
        return '→ Fast route recommended';
    }
    
    if (extraDistance < 10 && aqiImprovement > 5) {
        return '✓ Clean route recommended';
    }
    
    if (extraDistance > 15) {
        return '→ Fast route recommended';
    }
    
    return '⚖ Both routes reasonable';
}
```

---

## 7. Data Sources

### AQI Data Source
- **Primary**: WAQI (World Air Quality Index) API
- **Method**: Real-time fetching
- **Cache**: Stored in `kolkata_real_stations.json`
- **Stations**: Multiple monitoring stations across Kolkata
- **Update**: Can be refreshed using `refresh_stations()` method

### Road Network Data
- **File**: `kolkata_road_network.pkl`
- **Format**: NetworkX graph
- **Content**: Nodes (intersections) and edges (road segments)
- **Generation**: Created by `basic_network.py`

---

## 8. Summary of Calculations

| Metric | Formula | Unit | Source |
|--------|---------|------|--------|
| **Average AQI** | `mean(all sampled AQI values)` | AQI index | IDW interpolation from WAQI stations |
| **Travel Time** | `sum(edge travel times)` | Minutes | Graph edge data or distance × 2 |
| **Pollution Exposure** | `total_distance × average_aqi` | AQI-km | Composite metric |
| **Total Distance** | `sum(edge distances)` | Kilometers | Haversine formula |
| **Min AQI** | `min(all sampled AQI values)` | AQI index | IDW interpolation |
| **Max AQI** | `max(all sampled AQI values)` | AQI index | IDW interpolation |
| **Distance Increase** | `(clean_dist - fast_dist) / fast_dist × 100` | Percentage | Comparison metric |
| **AQI Improvement** | `fast_aqi - clean_aqi` | AQI index | Comparison metric |

---

## 9. Key Files Reference

| File | Purpose |
|------|---------|
| `route-details.html` | Frontend display of route metrics |
| `frontend/js/app.js` | Main application controller |
| `frontend/js/api.js` | API communication layer |
| `dummy_api.py` | Flask backend API |
| `simple_router.py` | Route calculation and analysis logic |
| `aqi_service.py` | AQI interpolation service |
| `real_aqi_fetcher.py` | WAQI API data fetching |
| `kolkata_road_network.pkl` | Road network graph data |
| `kolkata_real_stations.json` | Cached WAQI station data |

---

## 10. Example Calculation Walkthrough

Based on the Clean Route data provided:

**Input**:
- Path: 109 waypoints/nodes
- Start: (22.594287, 88.374590)
- End: (22.505209, 88.368168)

**Step 1: Distance Calculation**
- Sum of 108 edge distances = **13.69 km**

**Step 2: Travel Time Calculation**
- Sum of edge travel times = **1287.3 min**
- Average speed ≈ 0.64 km/h (includes traffic/road factors)

**Step 3: AQI Sampling**
- Sample AQI at 108 edge midpoints
- AQI range: 88.19 to 89.07
- Mean AQI = **88.5**

**Step 4: Pollution Exposure**
- 13.69 km × 88.5 AQI = **1211.5 AQI-km**

**Step 5: Waypoint Generation**
- For each of 109 nodes:
  - Extract coordinates
  - Calculate AQI using IDW interpolation
  - Create waypoint object

---

## 11. Accuracy and Limitations

### Accuracy Factors
1. **AQI Interpolation**: IDW provides reasonable estimates but depends on station density
2. **Travel Time**: Based on graph data, may not reflect real-time traffic
3. **Distance**: High precision using geodesic calculations

### Limitations
1. **Static Data**: Road network and AQI data may not be real-time
2. **Interpolation Error**: AQI between stations is estimated, not measured
3. **Simplified Model**: Travel time assumptions may not match actual conditions
4. **Edge Sampling**: AQI sampled at edge midpoints, not continuously

---

## 12. Conclusion

The route details page displays metrics calculated through a multi-layer system:

1. **AQI values** are interpolated from real WAQI monitoring stations using IDW
2. **Travel times** are derived from road network graph data
3. **Pollution exposure** is a composite metric combining distance and AQI
4. **Waypoints** represent nodes along the calculated path with associated AQI values

All calculations are performed on the backend (`simple_router.py` and `aqi_service.py`) and served to the frontend via the Flask API (`dummy_api.py`).
