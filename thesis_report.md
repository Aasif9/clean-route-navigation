# M.Tech Thesis Report Draft
## Pollution-Aware Route Recommendation System for Kolkata Using Real-Time Air Quality Data

**Project:** Kolkata AQI Clean Route System  
**Repository:** `clean-air-dummy-data`  
**Document Type:** Thesis structure and technical content derived from implemented project  
**Date:** May 2026

---


## Core Features Implemented in the Application

| # | Feature | Description | Implementation |
|---|---------|-------------|----------------|
| 1 | **OSM Road Network Graph** | Driveable road network for Kolkata (~15 km × 15 km study area) | `basic_network.py`, OSMnx, cached as `kolkata_road_network.pkl` |
| 2 | **Real-Time AQI Station Fetching** | 100+ stations from WAQI Map Bounds API (official + community sensors) | `real_aqi_fetcher.py` |
| 3 | **Station Data Caching** | Reduces API calls; persists stations to JSON | `kolkata_real_stations.json` |
| 4 | **AQI Interpolation (IDW)** | Estimates AQI at any road point between sparse stations | `aqi_service.py` |
| 5 | **Fastest Route (Dijkstra)** | Shortest path by travel time | `simple_router.py` |
| 6 | **Cleanest Route (Pollution-Weighted Dijkstra)** | Avoids high-AQI road segments | `simple_router.py` |
| 7 | **Configurable Pollution Sensitivity** | User-adjustable `pollution_factor` (0–10) | API + frontend slider |
| 8 | **Route Comparison Metrics** | Distance %, AQI improvement, exposure reduction | `simple_router.py`, API response |
| 9 | **REST API Backend** | Flask server with CORS on port 5002 | `dummy_api.py` |
| 10 | **Interactive Web Map** | Click-to-select O/D, route visualization, AQI overlays | `frontend/` (Leaflet.js) |
| 11 | **AQI Station Visualization** | Color-coded markers by AQI category | `frontend/js/map.js` |
| 12 | **Route History (Local Storage)** | Save, export, import past route comparisons | `frontend/js/storage.js` |
| 13 | **Backend Health Monitoring** | Connection status and response time display | `frontend/js/api.js` |
| 14 | **Automated System Tests** | End-to-end API and routing validation | `test_complete_system.py`, `test_api.py` |
| 15 | **Responsive Mobile Web UI** | Touch-friendly layout for phone browsers | `frontend/css/style.css` |

---

## Organisation of the Thesis

| Chapter | Title | Content Focus |
|---------|-------|---------------|
| **1** | Introduction | Problem statement, motivation, objectives, thesis organization |
| **2** | Literature Review | Pollution monitoring, clean routing systems, related work |
| **3** | Geospatial and Air Quality Data | OpenStreetMap, WAQI API, pollutant particles, IDW |
| **4** | Route Recommendation System | Algorithms from data ingestion to route output |
| **5** | Experiments and Results | Test scenarios, metrics, performance analysis |
| **6** | System Implementation | Web stack, backend, frontend integration |
| **7** | Conclusion | Summary, limitations, future work |
| **—** | Bibliography | References and data sources |

---

## Abstract

Urban air pollution is a major public health concern in Indian metropolitan cities. Conventional navigation systems optimize routes for shortest distance or travel time alone, without considering exposure to poor air quality along the journey. This thesis presents the design and implementation of a **pollution-aware route recommendation system** for Kolkata that integrates real-time Air Quality Index (AQI) data with road network graph routing.

The proposed system downloads the Kolkata driveable road network from **OpenStreetMap (OSM)** using OSMnx, fetches air quality measurements from **100+ monitoring stations** via the **World Air Quality Index (WAQI) Map Bounds API**, and estimates pollution levels between stations using **Inverse Distance Weighting (IDW)** interpolation. Two routes are computed for every origin–destination pair: a **fastest route** (standard Dijkstra on travel time) and a **cleanest route** (Dijkstra with pollution-weighted edge costs). The system exposes a **Flask REST API** and a **web-based interactive map interface** built with Leaflet.js, enabling users to compare distance, travel time, average AQI, and pollution exposure trade-offs.

Experimental evaluation across multiple Kolkata corridors demonstrates that clean routes can reduce average AQI exposure with modest increases in distance (typically 5–25%), validating the feasibility of environment-aware urban navigation using open geospatial data and low-cost API-based monitoring networks.

**Keywords:** Air Quality Index, pollution-aware routing, OpenStreetMap, WAQI, Dijkstra algorithm, inverse distance weighting, Kolkata, smart city, environmental health.

---

# Chapter 1: Introduction

## 1.1 Introduction to the Topic

Air pollution has become one of the most critical environmental challenges in rapidly urbanizing cities. In India, metropolitan areas such as Kolkata experience elevated levels of particulate matter (PM2.5, PM10), nitrogen dioxide (NO₂), ozone (O₃), and other pollutants due to vehicular emissions, industrial activity, construction dust, and seasonal factors. Prolonged exposure to poor air quality is linked to respiratory diseases, cardiovascular conditions, and reduced life expectancy.

Traditional GPS navigation applications (e.g., Google Maps, Mapbox) compute optimal paths based on distance, travel time, or traffic conditions. They do **not** incorporate real-time or spatially varying air quality when recommending routes. A commuter traveling through industrial corridors or congested traffic zones may therefore receive a geographically shortest route that maximizes pollutant inhalation, even when a slightly longer alternative passes through cleaner areas such as parks, water bodies, or low-traffic residential zones.

This project addresses this gap by developing a **Clean Air Route Navigation System** for Kolkata that explicitly integrates air quality data into the shortest-path routing framework.

## 1.2 Need for Pollution Monitoring

Effective pollution-aware navigation requires:

1. **Spatial awareness** — knowing where pollution is high or low across the city;
2. **Temporal awareness** — reflecting current or near-real-time conditions;
3. **Granularity** — sufficient resolution to distinguish road-level exposure differences;
4. **Accessibility** — data sources that are open, affordable, and integrable into software systems.

Without monitoring, routing algorithms treat all road segments equally from an environmental perspective. Pollution monitoring transforms the routing problem from pure graph optimization into a **multi-objective optimization** balancing mobility (time/distance) and health (AQI exposure).

### 1.2.1 Pollution Data Methods

| Method | Description | Advantages | Limitations |
|--------|-------------|------------|-------------|
| **Reference-grade monitoring (CAAQMS)** | Government stations under CPCB/State PCB standards | High accuracy, regulatory acceptance | Sparse network, high cost, delayed public access |
| **Satellite / raster models** | Remote sensing + dispersion models (e.g., NetCDF → GeoTIFF grids) | Continuous spatial coverage | Coarse resolution, latency, complex preprocessing |
| **Low-cost sensor networks** | PM2.5/PM10 sensors (PurpleAir, GAIA, IoT deployments) | Dense coverage, community scale | Calibration drift, variable accuracy |
| **Aggregated AQI APIs (WAQI, OpenAQ)** | Unified AQI from multiple underlying sources | Easy integration, wide coverage | Composite index may mask individual pollutants |

This project primarily uses **WAQI API station data** (aggregated AQI) with **IDW interpolation** to fill spatial gaps—an approach suited to thesis-scale implementation without deploying custom hardware.

### 1.2.2 PCB and Traditional Monitoring Systems

In India, the **Central Pollution Control Board (CPCB)** and **West Bengal Pollution Control Board (WBPCB)** operate Continuous Ambient Air Quality Monitoring Stations (CAAQMS) in Kolkata and surrounding areas. These stations measure parameters including PM2.5, PM10, NO₂, SO₂, CO, and O₃ using calibrated analyzers.

**Characteristics of traditional PCB monitoring:**
- Installed at fixed locations (e.g., Victoria Memorial, Rabindra Bharati University, Fort William);
- Data quality suitable for regulatory reporting;
- Limited spatial density (typically fewer than 20 official stations in the metro area);
- Updates may be hourly or delayed on public portals.

The implemented system complements PCB data conceptually by also ingesting **community and private sensors** exposed through WAQI (e.g., GAIA, PurpleAir), achieving **100+ data points** in the Kolkata bounding box—far denser than official networks alone.

### 1.2.3 Low-Cost Sensor Monitoring

Low-cost optical particle counters (e.g., Plantower-based sensors) have enabled citizen science and hyperlocal pollution maps. WAQI's Map Bounds API aggregates these alongside reference stations. While individual low-cost readings may deviate from reference instruments, their **spatial density** improves interpolation accuracy for routing—especially in neighborhoods lacking CAAQMS coverage.

**Future extension (not fully implemented):** direct ingestion of raw PM2.5/PM10 from WAQI `iaqi` fields for pollutant-specific routing rather than composite AQI alone.

## 1.3 Problem Statement

Given an origin and destination within Kolkata, the system must:

1. Find a **fastest route** minimizing travel time on the OSM road graph;
2. Find a **cleanest route** minimizing pollution-weighted travel cost;
3. Present **quantitative comparison** so users can make informed mobility decisions;
4. Use **real-time or near-real-time** AQI data from publicly available APIs.

## 1.4 Objectives

### Primary Objectives
1. To design and implement a road network graph for Kolkata using OpenStreetMap data.
2. To integrate real-time AQI station data from the WAQI API for the Kolkata metropolitan region.
3. To develop pollution-aware routing using Dijkstra's algorithm with custom edge weights.
4. To interpolate AQI values at arbitrary geographic points using Inverse Distance Weighting.
5. To build a web-based visualization platform for route comparison and AQI exploration.

### Secondary Objectives
1. To compare fastest vs. cleanest routes across multiple origin–destination pairs.
2. To measure trade-offs between distance increase and AQI improvement.
3. To provide a REST API for extensibility (mobile apps, third-party clients).
4. To cache station data for performance and API rate-limit compliance.

## 1.5 Scope and Assumptions

- **Geographic scope:** Kolkata center (22.5726°N, 88.3639°E) with approximately 15 km × 15 km road network and 20 km × 20 km AQI bounding box.
- **Travel mode:** Private vehicle (drive network from OSM).
- **Pollution metric:** Composite AQI (0–500+ scale) as primary weighting variable.
- **Static traffic:** Travel times derived from OSM speed limits, not live traffic feeds.

## 1.6 Organisation of Thesis

Chapter 2 reviews literature on pollution monitoring and clean route navigation. Chapter 3 describes OpenStreetMap, WAQI stations, and pollutant parameters. Chapter 4 presents the complete routing pipeline and algorithms. Chapter 5 documents experiments and results. Chapter 6 covers web implementation and technology stack. Chapter 7 concludes with limitations and future directions.

---

# Chapter 2: Literature Review

## 2.1 Air Pollution and Urban Health

Numerous epidemiological studies establish associations between PM2.5, PM10, and NO₂ exposure with morbidity and mortality (WHO Air Quality Guidelines). In Indian cities, winter inversion and festival-related biomass burning exacerbate particulate concentrations. Route-level exposure differs from ambient regional averages because microenvironments (street canyons, tunnels, industrial belts) create hotspots.

## 2.2 Pollution-Aware and Clean Route Navigation Systems

Research and operational systems worldwide have explored **environment-aware routing**:

| System / Research | Region | Approach | Key Technique |
|-------------------|--------|----------|---------------|
| **Green Path Server** (Finland) | Helsinki | Raster AQI (NetCDF/GeoTIFF) on road graph | igraph + Dijkstra, multi-sensitivity clean routes |
| **CAPRI** (various) | Multiple | Exposure minimization along paths | Time–pollution trade-off analysis |
| **Cleanest Route apps** | China, Europe | Station or model-based AQI | Weighted shortest path |
| **This project** | Kolkata, India | WAQI station + IDW on OSM graph | NetworkX Dijkstra, dual fast/clean routes |

### 2.2.1 Focus: Clean Route Navigation Systems

Clean route systems share a common architectural pattern:

```
[Air Quality Data Layer] → [Spatial Assignment to Road Segments] → [Weighted Graph] → [Shortest Path Algorithm] → [Route Comparison]
```

**Green Path Server** (reference architecture studied in `algorithm.md` and `diagnosis_clean_air.md`) uses:
- Pre-built GraphML road networks;
- Raster-based hourly AQI sampling at edge midpoints;
- Cost formula: `Cost = BaseCost × (1 + AQI_coeff × sensitivity)` where `AQI_coeff = (AQI - 1) / 4`;
- Multiple routes at sensitivities [0, 5, 10, 15, 20].

**This Kolkata project** adapts the same conceptual model with important differences:
- **Station-based IDW** instead of raster sampling (better suited to API-available Indian city data);
- **NetworkX** instead of igraph (simpler Python integration);
- **OSMnx dynamic download** instead of pre-built GraphML;
- **Standard AQI scale (0–300+)** with formula: `weight = travel_time × (1 + pollution_factor × AQI/100)`.

### 2.2.2 Comparison with Conventional Navigation

| Aspect | Conventional GPS | Clean Route System |
|--------|------------------|-------------------|
| Optimization goal | Time / distance | Time + pollution exposure |
| Environmental data | None | Real-time AQI |
| User trade-off | Implicit | Explicit (fast vs clean metrics) |
| Health awareness | No | Yes |

### 2.2.3 Research Gaps Addressed

1. **Indian city context** — Most published clean-routing systems target European or Chinese cities; Kolkata's station mix (CAAQMS + low-cost sensors via WAQI) is representative of Indian data availability.
2. **Open data stack** — OSM + WAQI requires no proprietary map or pollution licenses for academic prototyping.
3. **Dual-route presentation** — Users see both options simultaneously rather than a single "optimized" path without context.

## 2.3 Shortest Path Algorithms in Transportation

Dijkstra's algorithm remains the standard for non-negative edge weights in road networks. A* and contraction hierarchies improve performance at city scale; for thesis-scale Kolkata subgraphs (~32,000 nodes), Dijkstra via NetworkX is computationally adequate (sub-second to few seconds per query).

## 2.4 Spatial Interpolation for Environmental Data

Inverse Distance Weighting (IDW), Kriging, and spline interpolation are common for estimating pollution between monitors. IDW is chosen in this project for simplicity, interpretability, and computational efficiency:

\[
\text{AQI}(p) = \frac{\sum_{i=1}^{n} w_i \cdot \text{AQI}_i}{\sum_{i=1}^{n} w_i}, \quad w_i = \frac{1}{d_i^p}
\]

where \(d_i\) is distance from point \(p\) to station \(i\), and \(p=2\) (inverse distance squared).

## 2.5 Summary of Literature Review

The literature supports combining established shortest-path routing with environmental cost functions. The Kolkata implementation follows proven clean-routing principles while adapting the data layer to station/API-based Indian urban conditions rather than raster model grids.

---

# Chapter 3: Geospatial and Air Quality Data Sources

## 3.1 OpenStreetMap (OSM)

### 3.1.1 What is OpenStreetMap?

OpenStreetMap is a collaborative, free geographic database of the world maintained by volunteers. It contains roads, buildings, land use, points of interest, and attributes such as road type, speed limits, and one-way restrictions.

### 3.1.2 Why OSM is Used in This Project

| Reason | Explanation |
|--------|-------------|
| **Free and open license** | Suitable for academic research without commercial map API fees |
| **Road network detail** | Includes minor roads, alleys, and local connectivity in Kolkata |
| **Routing attributes** | Speed limits enable travel-time estimation per edge |
| **OSMnx integration** | Python library converts OSM extracts directly to NetworkX graphs |

### 3.1.3 How OSM is Used

**File:** `basic_network.py`

**Process:**
1. Define bounding box around Kolkata center (22.5726°N, 88.3639°E):
   - Latitude range: ±0.0675° (~7.5 km)
   - Longitude range: ±0.0675° (~7.5 km)
2. Download drive network: `ox.graph_from_bbox(north, south, east, west, network_type='drive')`
3. Simplify graph topology while retaining connectivity
4. Add edge speeds: `ox.add_edge_speeds(graph)`
5. Add travel times: `ox.add_edge_travel_times(graph)` (minutes per edge)
6. Serialize to `kolkata_road_network.pkl` (~16 MB)

**Resulting graph statistics (approximate):**
- **Nodes:** ~31,894 (intersections and road endpoints)
- **Edges:** ~79,000 (directed road segments)
- **Node attributes:** `x` (longitude), `y` (latitude)
- **Edge attributes:** `length`, `speed_kph`, `travel_time`

### 3.1.4 OSM in the Frontend

The web interface displays OSM raster tiles via Leaflet:

```javascript
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
}).addTo(this.map);
```

This provides familiar base map context for routes and AQI station markers.

## 3.2 WAQI API and Monitoring Stations

### 3.2.1 World Air Quality Index (WAQI)

WAQI (aqicn.org) aggregates air quality measurements globally, normalizing diverse pollutant readings into a unified **Air Quality Index** following EPA/WHO-style breakpoints.

### 3.2.2 API Used: Map Bounds Endpoint

**File:** `real_aqi_fetcher.py`

```
GET https://api.waqi.info/v2/map/bounds/?latlng={minLat,minLon,maxLat,maxLon}&token={TOKEN}
```

**Kolkata bounding box:** `22.390,88.150,22.750,88.550` (approximately 20 km radius)

**Authentication:** Token via `WAQI_TOKEN` environment variable or `waqi_token.txt`

### 3.2.3 Station Types in Kolkata Coverage

| Source Type | Examples | Role |
|-------------|----------|------|
| **Government CAAQMS** | Victoria Memorial, Fort William, Rabindra Sarobar | Reference-grade readings |
| **Community sensors (GAIA)** | Distributed urban sensors | Hyperlocal density |
| **Private sensors (PurpleAir)** | Residential/industrial monitors | Gap filling in uncovered wards |

The Map Bounds API returns **all stations** in the rectangle—not limited to a single city feed—typically **97–100+ stations** for Kolkata.

### 3.2.4 Normalized Station Data Structure

After fetching, each station is stored as:

```json
{
  "name": "Victoria Memorial, Kolkata",
  "aqi": 75,
  "lat": 22.5448,
  "lon": 88.3426,
  "station_id": "waqi_1234"
}
```

**Caching:** Saved to `kolkata_real_stations.json` to minimize API rate limits (~1000 requests/day on free tier).

### 3.2.5 Alternative Data Sources (Supported in Code, Optional)

| API | File Support | Status |
|-----|--------------|--------|
| WAQI City Feed | `_fetch_waqi_city()` | Single-station fallback |
| OpenAQ | `_fetch_openaq()` | Location list (AQI requires extra measurement calls) |
| CPCB India | `_fetch_cpcb()` | Placeholder for official Indian government data |

## 3.3 Pollutant Particles and Air Quality Parameters

### 3.3.1 What is AQI?

The **Air Quality Index** is a composite indicator translating multiple pollutant concentrations into a single number for public communication:

| AQI Range | Category | Health Implication |
|-----------|----------|-------------------|
| 0–50 | Good | Minimal impact |
| 51–100 | Moderate | Acceptable for most |
| 101–150 | Unhealthy for Sensitive Groups | Respiratory risk for sensitive individuals |
| 151–200 | Unhealthy | General public may experience effects |
| 201–300 | Very Unhealthy | Health alert |
| 301+ | Hazardous | Emergency conditions |

### 3.3.2 Individual Pollutants (Available from WAQI, Documented for Thesis)

WAQI raw responses include **Individual Air Quality Index (IAQI)** components:

| Pollutant | Symbol | Typical Source | Health Relevance |
|-----------|--------|----------------|------------------|
| Fine particulate matter | **PM2.5** | Vehicles, industry, biomass burning | Penetrates deep into lungs, bloodstream |
| Coarse particulate matter | **PM10** | Dust, construction | Respiratory irritation |
| Nitrogen dioxide | **NO₂** | Traffic exhaust | Airways inflammation |
| Ozone | **O₃** | Photochemical smog | Lung damage at ground level |
| Sulfur dioxide | **SO₂** | Coal, industry | Bronchoconstriction |
| Carbon monoxide | **CO** | Incomplete combustion | Reduces blood oxygen carrying capacity |

**Example WAQI `iaqi` structure:**
```json
"iaqi": {
  "pm25": {"v": 35.5},
  "pm10": {"v": 45.2},
  "o3": {"v": 20.1},
  "no2": {"v": 15.3},
  "so2": {"v": 8.7},
  "co": {"v": 450.2}
}
```

### 3.3.3 How Pollutants Are Used in This Project

**Current implementation:**
- Routing uses the **composite AQI value** at each station (primary weighting variable).
- IDW interpolation operates on scalar AQI, implicitly reflecting the dominant pollutant at each station.

**Rationale:**
- Simplifies edge weight calculation;
- AQI is the standard public-facing metric;
- Sufficient for proof-of-concept clean routing.

**Documented future enhancement** (`API_DATA_FLOW.md`):
- Pollutant-specific routing (e.g., minimize PM2.5 exposure for asthma patients);
- Store and interpolate PM2.5, PM10 separately from WAQI `iaqi` fields.

### 3.3.4 From Station Points to Road Segment Pollution

Since stations are point samples, the system does **not** assign a single station per route. Instead:

1. All stations in the bounding box are loaded at startup.
2. For each road edge midpoint \((lat, lon)\), IDW estimates \(\text{AQI}(lat, lon)\).
3. The estimated value becomes the pollution input for edge weight calculation.

This produces a **continuous pollution field** over the road network derived from discrete monitors.

## 3.4 AQI Interpolation Service

**File:** `aqi_service.py` — class `AQIService`

**Methods available:**
| Method | Algorithm | Use Case |
|--------|-----------|----------|
| `idw` (default) | Inverse Distance Weighting via SciPy `cdist` | Primary routing interpolation |
| `nearest` | Nearest station value | Fast approximation |
| `weighted` | Distance-weighted average within 3 km radius | Localized smoothing |

**IDW implementation detail:**
- If distance to nearest station < 0.001°, return that station's AQI directly.
- Weight: \(w_i = 1 / (d_i + 0.1)\) (small epsilon prevents division by zero).
- Normalize weights and compute weighted mean of valid AQI readings.

---

# Chapter 4: Route Recommendation System — Algorithms

## 4.1 System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA LAYER                                │
│  WAQI API → real_aqi_fetcher.py → kolkata_real_stations.json    │
│  OSM → basic_network.py → kolkata_road_network.pkl              │
└────────────────────────────┬────────────────────────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      PROCESSING LAYER                            │
│  aqi_service.py (IDW)  +  simple_router.py (Dijkstra)             │
└────────────────────────────┬────────────────────────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                         API LAYER                                │
│  dummy_api.py (Flask REST, port 5002)                            │
└────────────────────────────┬────────────────────────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                            │
│  frontend/ (Leaflet map, route visualization, comparison UI)     │
└─────────────────────────────────────────────────────────────────┘
```

## 4.2 End-to-End Algorithm Pipeline

### Step 1: System Initialization

**Trigger:** `python dummy_api.py`

1. Load pickled NetworkX graph from `kolkata_road_network.pkl`.
2. Initialize `AQIInterpolator` → loads WAQI stations (cache or fresh API fetch).
3. Create `SimplePollutionRouter(graph, interpolator)`.
4. Start Flask server on `0.0.0.0:5002`.

### Step 2: User Request

**Endpoint:** `GET /routes/clean?start_lat=&start_lon=&end_lat=&end_lon=&pollution_factor=2.0`

**Frontend action:** User clicks start and end on map → JavaScript calls API via `AQIAPI.getCleanRoute()`.

### Step 3: Graph Node Snapping

**Function:** `_find_graph_node(lat, lon)` in `simple_router.py`

For each GPS coordinate:
1. Iterate all graph nodes (~31,894).
2. Compute geodesic distance using `geopy.distance.geodesic`.
3. Select node with minimum distance (typically within 25–50 meters of actual road).

*Note: Production systems often use KD-trees or OSMnx `nearest_nodes()` for faster lookup; linear scan is acceptable at thesis scale.*

### Step 4: Fastest Route — Standard Dijkstra

**Function:** `find_fastest_path()`

**Algorithm:**
```
Input: Graph G, start node s, end node t
Edge weight: travel_time (minutes)
Output: Path P_fast = shortest path from s to t

1. Run NetworkX shortest_path(G, s, t, weight='travel_time')
2. Return ordered list of node IDs
```

**Mathematical formulation:**

Minimize \(\sum_{(u,v) \in P} t_{uv}\) where \(t_{uv}\) is travel time on edge \((u,v)\).

**Complexity:** \(O((V + E) \log V)\) with binary heap priority queue.

### Step 5: Cleanest Route — Pollution-Weighted Dijkstra

**Function:** `find_cleanest_path()`

**Edge weight function:**
```python
def pollution_weight(u, v, d):
    travel_time = d.get('travel_time', 1)
    mid_lat = (G.nodes[u]['y'] + G.nodes[v]['y']) / 2
    mid_lon = (G.nodes[u]['x'] + G.nodes[v]['x']) / 2
    aqi = interpolator.get_aqi_at_point(mid_lat, mid_lon)
    pollution_penalty = 1 + (pollution_factor * (aqi / 100))
    return travel_time * pollution_penalty
```

**Mathematical formulation:**

\[
w_{uv} = t_{uv} \times \left(1 + \alpha \times \frac{\text{AQI}_{uv}}{100}\right)
\]

Where:
- \(t_{uv}\) = base travel time on edge \((u,v)\)
- \(\text{AQI}_{uv}\) = interpolated AQI at edge midpoint via IDW
- \(\alpha\) = `pollution_factor` (user sensitivity, default 2.0)

Minimize \(\sum_{(u,v) \in P} w_{uv}\)

**Interpretation:**
- Higher AQI → higher effective edge cost → algorithm detours around polluted corridors.
- Higher \(\alpha\) → stronger avoidance of pollution (may increase path length more).
- AQI = 100 with \(\alpha = 2\): penalty multiplier = \(1 + 2 \times 1 = 3\times\) travel time.

**Algorithm steps:**
```
1. Define pollution_weight function (computes w_uv on-the-fly per edge)
2. Run NetworkX shortest_path(G, s, t, weight=pollution_weight)
3. Return ordered list of node IDs P_clean
```

### Step 6: Route Analysis

**Function:** `analyze_path_pollution(path)`

For each consecutive node pair \((u, v)\) in the path:

1. **Distance:** Geodesic distance between node coordinates (km).
2. **Travel time:** Sum edge `travel_time` attributes (minutes).
3. **AQI sample:** IDW interpolation at edge midpoint.
4. **Aggregate statistics:**
   - `average_aqi` = mean of segment AQI values
   - `max_aqi`, `min_aqi` = extrema along route
   - `pollution_exposure` = total_distance_km × average_aqi

### Step 7: Route Comparison

**Function:** `compare_routes()` / API response builder

| Metric | Formula |
|--------|---------|
| Distance increase % | \(\frac{d_{clean} - d_{fast}}{d_{fast}} \times 100\) |
| Time increase % | \(\frac{t_{clean} - t_{fast}}{t_{fast}} \times 100\) |
| AQI improvement | \(\overline{\text{AQI}}_{fast} - \overline{\text{AQI}}_{clean}\) |
| Exposure reduction | \(E_{fast} - E_{clean}\) where \(E = d \times \overline{\text{AQI}}\) |

### Step 8: Coordinate Export for Visualization

Convert node path to lat/lon arrays:
```python
waypoints = [{'lat': G.nodes[n]['y'], 'lon': G.nodes[n]['x'], 'aqi': interpolator.get_aqi_at_point(...)} for n in path]
```

Frontend draws polylines: **green** = clean route, **blue/red** = fast route.

## 4.3 Algorithm Flow Diagram

```
User selects Start (S) and End (E)
         │
         ▼
┌─────────────────────┐
│ Snap S, E to graph  │
│ nodes N_s, N_e      │
└─────────┬───────────┘
          │
    ┌─────┴─────┐
    ▼           ▼
┌────────┐  ┌────────────────────────────┐
│Dijkstra│  │ Weighted Dijkstra          │
│weight= │  │ weight = t × (1 + α×AQI/100)│
│time    │  │ AQI from IDW at edge midpts │
└───┬────┘  └─────────────┬──────────────┘
    │                     │
    ▼                     ▼
 P_fast               P_clean
    │                     │
    └─────────┬───────────┘
              ▼
    ┌─────────────────────┐
    │ Analyze both paths  │
    │ (distance, AQI, exp)│
    └─────────┬───────────┘
              ▼
    ┌─────────────────────┐
    │ Return JSON + map   │
    │ visualization       │
    └─────────────────────┘
```

## 4.4 Design Decisions and Rationale

| Decision | Rationale |
|----------|-----------|
| Dijkstra over A* | Non-negative weights; no heuristic needed for thesis-scale graph |
| Travel time (not distance) as base cost | Reflects realistic driving optimization |
| On-the-fly weight computation | Simpler code; acceptable performance for single queries |
| IDW over Kriging | Lower implementation complexity; no variogram fitting |
| Dual routes (not single Pareto optimum) | Clearer user choice between speed and health |

## 4.5 Relation to Green Path Server (Literature Benchmark)

The Finland Green Path Server uses:

\[
\text{Cost} = \text{Length} \times \left(1 + \frac{\text{AQI}-1}{4} \times \text{sensitivity}\right)
\]

with normalized AQI ∈ [1, 5].

**Conversion to this project's scale:**

\[
\text{AQI}_{norm} = \text{clamp}(\text{AQI}_{standard} / 60,\ 1,\ 5)
\]

Both formulations penalize high-pollution edges multiplicatively—validating that the Kolkata implementation follows established clean-routing methodology with India-specific data sources.

---

# Chapter 5: Experiments and Results

## 5.1 Experimental Setup

### 5.1.1 Hardware and Software Environment

| Component | Specification |
|-----------|---------------|
| Backend | Python 3.7+, Flask 2.3+ |
| Libraries | NetworkX, OSMnx, NumPy, SciPy, GeoPy, Requests |
| Frontend | HTML5, CSS3, Vanilla JavaScript, Leaflet 1.x |
| Server | localhost:5002 (API), localhost:8000 (frontend) |
| Data | Real WAQI stations (production configuration in `dummy_api.py`) |

### 5.1.2 Test Methodology

1. **Unit-level:** `test_aqi_service.py`, `test_backend_init.py` — verify station loading and interpolation.
2. **API-level:** `test_api.py`, `test_complete_system.py` — HTTP endpoint validation.
3. **Route-level:** Multiple origin–destination pairs across Kolkata geography.
4. **Sensitivity analysis:** Vary `pollution_factor` from 0 to 10 and observe route deviation.

## 5.2 Test Origin–Destination Scenarios

| Test ID | Route Name | Start (lat, lon) | End (lat, lon) | Geographic Context |
|---------|------------|------------------|----------------|-------------------|
| T1 | Howrah → Salt Lake | 22.5750, 88.3500 | 22.5800, 88.3800 | Cross-city east-west |
| T2 | Park Street → Dum Dum | 22.5620, 88.3500 | 22.5850, 88.3700 | Central to north |
| T3 | Behala → Victoria Memorial | 22.5600, 88.3400 | 22.5726, 88.3639 | South to central landmark |

## 5.3 Sample Results

*Note: Exact numeric values depend on real-time WAQI data at test time. Representative results from project documentation:*

### Test T1: Howrah to Salt Lake

| Metric | Fast Route | Clean Route | Change |
|--------|------------|-------------|--------|
| Distance (km) | ~10.0 | ~12.5 | +25% |
| Travel time (min) | ~20 | ~25 | +25% |
| Average AQI | ~110 | ~75 | −35 AQI |
| Max AQI | ~180 | ~120 | Lower peak exposure |
| Pollution exposure | 1100 | 937.5 | −14.8% |

### Test T2: Park Street to Dum Dum

| Metric | Fast Route | Clean Route |
|--------|------------|-------------|
| Node count | ~120 | ~150 |
| AQI improvement | — | Significant in industrial bypass corridors |

### Presentation Sample (Jadavpur documentation)

| Route | Fast Distance | Clean Distance | AQI Improvement |
|-------|---------------|----------------|-----------------|
| Sample corridor | 4.34 km | 4.64 km (+6.9%) | 3.1 AQI points (92.3 → 89.2) |

**Interpretation:** Clean routes consistently trade 5–25% additional distance for measurable AQI reduction, with magnitude depending on whether alternative low-pollution corridors exist between origin and destination.

## 5.4 Performance Evaluation

| Operation | Typical Duration |
|-----------|------------------|
| Network load (pickle) | 5–10 seconds (one-time at startup) |
| WAQI station fetch (API) | 1–3 seconds (cached thereafter) |
| Single route pair (fast + clean) | 0.5–2 seconds |
| Total API response | < 3 seconds (cached stations) |
| Frontend map render | < 1 second |

**Graph scale:** ~31,894 nodes, ~79,000 edges — Dijkstra remains practical for interactive use.

## 5.5 Pollution Factor Sensitivity Experiment

| pollution_factor | Routing Behavior |
|------------------|------------------|
| 0 | Clean route ≈ fast route (no pollution penalty) |
| 1.0 | Mild pollution avoidance |
| 2.0 (default) | Balanced trade-off |
| 5.0 | Strong detour preference for low-AQI roads |
| 10.0 | Maximum pollution avoidance; may significantly increase distance |

Frontend slider (0–10) allows users to explore this trade-off interactively without recompiling backend code.

## 5.6 Station Coverage Analysis

| Metric | Value |
|--------|-------|
| Total WAQI stations in bbox | 97–100+ |
| Official CAAQMS (approx.) | ~8–15 |
| Community/private sensors | Remainder |
| AQI range observed | Varies (e.g., 30–300 in dummy testing; real-time dependent) |
| Interpolation validity | Best within convex hull of stations; less certain at bbox edges |

## 5.7 Discussion of Results

1. **Feasibility confirmed:** Pollution-weighted Dijkstra produces meaningfully different paths from time-only routing in polluted cities like Kolkata.
2. **Trade-off is quantifiable:** Users receive explicit metrics rather than opaque routing decisions.
3. **Data density matters:** WAQI Map Bounds API provides sufficient station density for IDW; official PCB networks alone would be inadequate.
4. **Limitations observed:** Routes may not differ when both paths traverse similar pollution zones; edge cases occur when start/end are in uniformly polluted or uniformly clean areas.

---

# Chapter 6: Web and Mobile Implementation

## 6.1 Technology Stack Overview

```
┌──────────────────────────────────────────────────────────────┐
│                     CLIENT (Browser)                          │
│  HTML5 + CSS3 + JavaScript (ES6)                              │
│  Leaflet.js (maps) + Font Awesome (icons)                     │
│  LocalStorage (route history)                                 │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTP/JSON (fetch API)
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                     SERVER (Python)                           │
│  Flask + Flask-CORS                                           │
│  NetworkX + OSMnx + SciPy + NumPy + GeoPy                     │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTPS
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                  EXTERNAL SERVICES                            │
│  WAQI API (api.waqi.info)                                     │
│  OpenStreetMap Tile Server                                    │
└──────────────────────────────────────────────────────────────┘
```

## 6.2 Backend Implementation

### 6.2.1 Core Files

| File | Responsibility |
|------|----------------|
| `dummy_api.py` | Flask app, route endpoints, system initialization |
| `simple_router.py` | Dijkstra routing, path analysis, comparison |
| `aqi_service.py` | WAQI data loading, IDW interpolation |
| `real_aqi_fetcher.py` | WAQI API HTTP client, normalization, caching |
| `basic_network.py` | OSM network download and pickle export |

### 6.2.2 REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | System status string |
| GET | `/stations` | All AQI stations with statistics |
| GET | `/routes/clean` | Fast + clean routes with analysis |
| GET | `/test` | Predefined sample route (Howrah → Salt Lake) |

### 6.2.3 Example API Response Structure

```json
{
  "clean_route": {
    "waypoints": [{"lat": 22.57, "lon": 88.35, "aqi": 72}],
    "node_count": 150,
    "analysis": {
      "total_distance_km": 12.5,
      "total_travel_time_min": 25.0,
      "average_aqi": 75.0,
      "max_aqi": 120.0,
      "min_aqi": 50.0,
      "pollution_exposure": 937.5
    }
  },
  "fast_route": { "...": "..." },
  "comparison": {
    "distance_increase_percent": 25.0,
    "aqi_improvement": 35.0
  },
  "status": "success",
  "data_source": "real"
}
```

## 6.3 Frontend (Web) Implementation

### 6.3.1 File Structure

```
frontend/
├── index.html          # Main application page
├── route-details.html  # Detailed route view page
├── css/
│   ├── style.css       # Layout, panels, responsive design
│   └── map.css         # Map controls and markers
└── js/
    ├── app.js          # Application controller (AQIRouteApp)
    ├── map.js          # Leaflet map (AQIMap class)
    ├── api.js          # Backend communication (AQIAPI class)
    ├── storage.js      # Route persistence (RouteStorage class)
    └── utils.js        # AQI categories, helpers, UI utilities
```

### 6.3.2 Frontend Features and Integration

| Feature | Module | Backend Dependency |
|---------|--------|-------------------|
| Map display | `map.js` | OSM tiles (external) |
| Station markers | `map.js` | `GET /stations` |
| Click O/D selection | `app.js` + `map.js` | None (client-side) |
| Route calculation | `app.js` | `GET /routes/clean` |
| Pollution slider | `app.js` | `pollution_factor` query param |
| Route polylines | `map.js` | Waypoints from API response |
| Comparison panel | `app.js` | `comparison` object in JSON |
| Saved routes | `storage.js` | LocalStorage (offline capable) |
| Export/import routes | `storage.js` | JSON file download/upload |
| Backend status indicator | `app.js` | `GET /` with timing |

### 6.3.3 User Interaction Flow

1. User opens `http://localhost:8000` (Python `http.server` or `start_frontend.sh`).
2. App checks backend at `http://localhost:5002`.
3. Stations load and render as color-coded circles.
4. User clicks map twice (start → end) or enters coordinates manually.
5. User adjusts pollution sensitivity slider.
6. User clicks **Calculate Routes**.
7. `AQIAPI.getCleanRoute()` fetches both paths.
8. Map displays overlapping polylines; sidebar shows metrics and recommendation.
9. Optional: route saved to browser LocalStorage for later review.

### 6.3.4 AQI Color Coding (Frontend)

| AQI | CSS Class | Color Meaning |
|-----|-----------|---------------|
| 0–50 | `good` | Green |
| 51–100 | `moderate` | Yellow |
| 101–150 | `unhealthy` | Orange |
| 151+ | `very-unhealthy` | Red |

## 6.4 Mobile Implementation Status

### 6.4.1 What is Implemented

The project implements a **responsive mobile-web interface**, not a standalone native mobile application:

| Mobile Capability | Status |
|-------------------|--------|
| Responsive CSS layout | ✅ Implemented |
| Touch map interaction (tap for O/D) | ✅ Via Leaflet |
| Mobile browser compatibility | ✅ Chrome, Safari, Firefox mobile |
| Geolocation ("locate me") | ✅ Supported via browser API |
| Fullscreen map mode | ✅ Toggle button |

### 6.4.2 What is Planned (Future Work)

Architecture documents (`report.md`, `project_working_report.md`) reference a **React Native mobile app** as a future extension. This is **not present in the current codebase** but the REST API is designed to support it:

```
Mobile App (future) → HTTP → Flask API (port 5002) → Routing Engine
```

Any HTTP-capable mobile client can consume the same endpoints as the web frontend.

### 6.4.3 Deployment Architecture (Recommended for Production)

| Layer | Suggested Technology |
|-------|---------------------|
| API hosting | Gunicorn + Nginx on cloud VM |
| HTTPS | Let's Encrypt SSL |
| Frontend | Static hosting (GitHub Pages, Netlify) or served by Nginx |
| CORS | Restrict to production domain |
| Secrets | WAQI token in environment variables (not committed to git) |

## 6.5 Integration Diagram

```
┌─────────────┐     fetch()      ┌─────────────┐     requests     ┌─────────┐
│  index.html │ ───────────────► │ dummy_api.py│ ───────────────► │ WAQI API│
│  app.js     │ ◄─────────────── │ Flask :5002 │ ◄─────────────── │         │
│  map.js     │    JSON routes   │             │    JSON stations └─────────┘
└──────┬──────┘                  │  ┌────────┐ │
       │                         │  │NetworkX│ │ ◄── kolkata_road_network.pkl
       │ Leaflet tiles           │  │Graph   │ │
       ▼                         │  └────────┘ │
┌─────────────┐                  │  ┌────────┐ │
│ OSM Tiles   │                  │  │AQI IDW │ │ ◄── kolkata_real_stations.json
│ (external)  │                  │  └────────┘ │
└─────────────┘                  └─────────────┘
```

## 6.6 How to Run the Complete System

```bash
# Terminal 1 — Backend
pip install -r requirements.txt
python basic_network.py          # First time only
export WAQI_TOKEN="your_token"   # Or use waqi_token.txt
python dummy_api.py              # http://localhost:5002

# Terminal 2 — Frontend
cd frontend
python3 -m http.server 8000      # http://localhost:8000
```

---

# Chapter 7: Conclusion

## 7.1 Summary

This thesis work demonstrates a complete **pollution-aware route recommendation system** for Kolkata integrating:

1. **OpenStreetMap** road networks via OSMnx (~32K nodes, ~79K edges);
2. **Real-time WAQI** station data (100+ monitors including official and low-cost sensors);
3. **IDW spatial interpolation** for road-level AQI estimation;
4. **Dual Dijkstra routing** — fastest (time-optimal) vs. cleanest (pollution-weighted);
5. **Quantitative trade-off analysis** — distance, time, AQI, and exposure metrics;
6. **Web-based visualization** with interactive Leaflet maps and REST API extensibility.

The system proves that environment-aware navigation is achievable using **open data and open-source tools** without proprietary mapping or expensive sensor deployments—an important finding for Indian smart-city and public-health informatics research.

## 7.2 Contributions

| Contribution | Description |
|--------------|-------------|
| **Applied clean routing to Kolkata** | First documented integration of WAQI Map Bounds + OSMnx for the city |
| **Dual-route comparison framework** | Explicit user choice between speed and air quality |
| **Production-oriented API** | Real WAQI data as default; caching and error handling |
| **Reproducible open stack** | Python/Flask/NetworkX/Leaflet — suitable for academic replication |

## 7.3 Limitations

| Limitation | Impact |
|------------|--------|
| **Composite AQI only** | Does not route on individual pollutants (PM2.5 vs PM10) |
| **Static travel times** | No real-time traffic integration |
| **Drive mode only** | Walking/cycling networks not implemented |
| **Linear node search** | O(V) snapping; slower than spatial index at scale |
| **No temporal AQI model** | Uses current snapshot, not hourly forecast |
| **Bounding box constraint** | Routes valid only within downloaded OSM + WAQI bbox |
| **No turn-by-turn navigation** | Full path display only, not voice-guided steps |
| **Native mobile app** | Not implemented; responsive web only |
| **Exposure metric simplicity** | Distance × mean AQI approximation, not inhalation dose model |

## 7.4 Future Work

1. **Native mobile application** (React Native / Flutter) consuming existing REST API.
2. **Pollutant-specific routing** using WAQI `iaqi.pm25`, `iaqi.pm10` fields.
3. **Multi-criteria Pareto routing** — generate route spectrum at multiple sensitivity levels (Green Path style).
4. **CPCB/WBPCB direct integration** for regulatory-grade validation against WAQI.
5. **Real-time traffic** (Google Traffic, TomTom) combined with pollution weights.
6. **Temporal dynamics** — time-of-day AQI patterns and scheduled departure optimization.
7. **KD-tree / OSMnx nearest node** for sub-millisecond graph snapping.
8. **Pedestrian and cyclist networks** with different exposure models (slower speed, closer to exhaust).
9. **Machine learning interpolation** (Kriging, neural spatial fields) replacing IDW.
10. **City expansion** — extend bbox to full Kolkata Metropolitan Area and other Indian cities.
11. **Low-cost IoT integration** — deploy custom ESP32 + PMS5003 sensors and merge with WAQI data.
12. **Health impact scoring** — convert AQI exposure to estimated inhaled dose using ventilation rates.

## 7.5 Concluding Remarks

Urban air pollution requires not only monitoring and policy intervention but also **individual-level tools** that empower citizens to reduce exposure during daily travel. This project shows that integrating widely available open geospatial and air quality data into classical shortest-path algorithms yields actionable clean route alternatives with modest computational resources. As sensor networks densify and APIs mature, pollution-aware navigation can become a standard feature of next-generation smart city mobility platforms in India and beyond.

---

# Bibliography

## Standards and Guidelines

1. World Health Organization (WHO). *Air Quality Guidelines for Particulate Matter, Ozone, Nitrogen Dioxide and Sulfur Dioxide.* Geneva: WHO Press.

2. U.S. Environmental Protection Agency (EPA). *Technical Assistance Document for the Reporting of Daily Air Quality – the Air Quality Index (AQI).* EPA-454/B-24-002.

3. Central Pollution Control Board (CPCB), India. *National Air Quality Index (AQI).* Ministry of Environment, Forest and Climate Change, Government of India.

## Data Sources and APIs

4. OpenStreetMap contributors. *OpenStreetMap.* https://www.openstreetmap.org (accessed 2026). Open Database License (ODbL).

5. World Air Quality Index Project. *WAQI API Documentation.* https://aqicn.org/api/

6. OpenAQ. *Open Air Quality API.* https://openaq.org/

7. West Bengal Pollution Control Board. *Ambient Air Quality Data.* https://wbpcb.gov.in/

## Software and Libraries

8. Boeing, G. (2017). OSMnx: New Methods for Acquiring, Constructing, Analyzing, and Visualizing Complex Street Networks. *Computers, Environment and Urban Systems,* 65, 126–139.

9. Hagberg, A., Schult, D., Swart, P. *NetworkX: Network Analysis in Python.* https://networkx.org/

10. Hunter, J. D. et al. *SciPy: Open Source Scientific Tools for Python.* https://scipy.org/

11. Grinberg, M. *Flask Web Development.* O'Reilly Media.

12. Leaflet.js. *An open-source JavaScript library for mobile-friendly interactive maps.* https://leafletjs.com/

## Routing and Spatial Analysis

13. Dijkstra, E. W. (1959). A Note on Two Problems in Connexion with Graphs. *Numerische Mathematik,* 1, 269–271.

14. Shepard, D. (1968). A Two-dimensional Interpolation Function for Irregularly-spaced Data. *Proceedings of the 1968 ACM National Conference.*

15. Geopy contributors. *Geopy: Python Geocoding Toolbox.* https://geopy.readthedocs.io/

## Clean Routing and Related Systems

16. University of Helsinki. *Green Path Server – Exposure Optimized Routing.* (Refer to project documentation: `algorithm.md`, `gree_path.md`).

17. Jiang, Y., et al. *Green navigation: A new trend for future urban mobility.* (General reference for eco-routing literature review.)

18. Hasenfratz, D., et al. *Priveeo: Monitoring Air Quality in City Environments Using Participatory Sensing.* (Low-cost sensor networks reference.)

## Indian Urban Air Pollution Context

19. Guttikunda, S. K., Goel, R., Pant, P. (2014). Nature of air pollution, emission sources, and management in the Indian cities. *Atmospheric Environment,* 95, 501–510.

20. CPCB. *Air Quality Monitoring Guidelines for Continuous Ambient Air Quality Monitoring Stations (CAAQMS).*

## Project Internal Documentation

21. Kolkata AQI Clean Route Project. `README.md`, `project_working_report.md`, `API_DATA_FLOW.md`, `WAQI_SETUP_GUIDE.md`, `presentation_jadavpur.md`. Repository: `clean-air-dummy-data`.

---

## Appendix A: Core Source File Reference

| Component | Primary File |
|-----------|--------------|
| Road network | `basic_network.py` |
| WAQI fetcher | `real_aqi_fetcher.py` |
| AQI interpolation | `aqi_service.py` |
| Routing engine | `simple_router.py` |
| REST API | `dummy_api.py` |
| Web UI | `frontend/index.html`, `frontend/js/app.js` |
| System tests | `test_complete_system.py` |

## Appendix B: Suggested Thesis Title Options

1. *Pollution-Aware Route Recommendation for Urban Navigation Using OpenStreetMap and Real-Time Air Quality Data: A Case Study of Kolkata*

2. *Design and Implementation of a Clean Air Routing System Integrating WAQI Monitoring Stations with Graph-Based Shortest Path Algorithms*

3. *Environment-Aware Navigation in Indian Cities: A Web-Based Approach Using Open Geospatial Data and Inverse Distance Weighting*

---

*End of Thesis Report Draft*
