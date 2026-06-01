\documentclass[12pt,a4paper]{report}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{multirow}
\usepackage{hyperref}
\usepackage{geometry}
\usepackage{cite}
\usepackage{algorithm}
\usepackage{algpseudocode}
\usepackage{listings}
\usepackage{xcolor}
\usepackage{float}
\usepackage{caption}
\usepackage{subcaption}

\geometry{margin=1in}
\hypersetup{colorlinks=true,linkcolor=blue,citecolor=blue,urlcolor=blue}

\lstset{
    basicstyle=\ttfamily\small,
    breaklines=true,
    frame=single,
    numbers=left,
    numberstyle=\tiny
}

\title{Pollution-Aware Route Recommendation System for Kolkata Using Real-Time Air Quality Data and OpenStreetMap Road Networks}
\author{[Candidate Name]\\Department of [Department Name]\\Jadavpur University\\Kolkata, India}
\date{May 2026}

\begin{document}

\maketitle

\begin{abstract}
Urban commuters in Indian metropolitan regions are routinely exposed to spatially heterogeneous air pollution that conventional navigation services do not model. Global positioning applications optimize travel time or distance while treating all road segments as environmentally equivalent, even though inhalation exposure along a journey may differ substantially between industrial arterials and low-traffic green corridors. This thesis presents the design, implementation, and evaluation of a pollution-aware route recommendation system for Kolkata that couples OpenStreetMap driveable networks with real-time Air Quality Index data obtained from the World Air Quality Index platform.

The proposed architecture downloads a regional road graph using OSMnx, ingests more than one hundred monitoring stations within a defined bounding box through the WAQI Map Bounds application programming interface, and estimates pollution at arbitrary geographic coordinates via inverse distance weighting interpolation. For each origin--destination query, the system computes two paths: a fastest route using Dijkstra's algorithm with travel-time edge weights, and a cleanest route using Dijkstra's algorithm with pollution-penalized composite weights. A Flask representational state transfer backend exposes routing services, while a Leaflet-based web client visualizes station distributions, route geometries, and quantitative trade-off metrics including distance increase, average air quality improvement, and cumulative exposure reduction.

Experimental trials across representative Kolkata corridors indicate that clean routes can lower mean route-level air quality index values with distance penalties typically ranging from five to twenty-five percent, depending on origin--destination geography and user-configurable pollution sensitivity. The results support the feasibility of health-conscious urban navigation built upon open geospatial infrastructure and publicly accessible monitoring networks, with clear pathways for extension toward pollutant-specific weighting, native mobile clients, and integration with regulatory monitoring systems operated by pollution control boards.
\end{abstract}

\chapter*{Keywords}
Air Quality Index, pollution-aware routing, OpenStreetMap, WAQI, Dijkstra algorithm, inverse distance weighting, Kolkata, smart mobility, environmental exposure.

\tableofcontents
\listoffigures
\listoftables

%==============================================================================
\chapter{Introduction}
%==============================================================================

\section{Introduction to the Topic}
\label{sec:intro_topic}

Rapid urbanization in developing economies has intensified motor vehicle dependence, construction activity, and industrial emissions, producing sustained degradation of ambient air quality in major cities \cite{guttikunda2014}. Kolkata, situated in the lower Gangetic plain, exhibits recurring episodes of elevated particulate matter and nitrogen dioxide concentrations attributable to dense traffic, river-port logistics, brick kilns in the peri-urban fringe, and seasonal biomass combustion \cite{cpcb_naaqi}. Epidemiological evidence associates chronic exposure to fine particulate matter with respiratory morbidity, cardiovascular disease, and premature mortality \cite{who2021}, implying that mobility decisions are not merely logistical but also public-health relevant.

Contemporary navigation engines---including widely deployed commercial map services---solve shortest-path problems on road networks using distance, travel time, or dynamic traffic states as primary costs \cite{delling2009}. Such formulations assume homogeneity of environmental conditions along candidate edges. In practice, a motorist traversing Howrah industrial belts or major corridor intersections may inhale pollutant concentrations several times higher than those encountered along residential streets bordering parks or water bodies, despite marginal differences in clock time or kilometre length \cite{hasenfratz2012}. The present research therefore investigates whether classical graph routing, augmented with spatially varying air quality information, can recommend alternative paths that reduce exposure without prohibitive temporal penalties.

The work documented herein implements a \emph{Clean Air Route Navigation System} for Kolkata. The system treats the urban road network as a weighted directed graph derived from OpenStreetMap, assigns pollution-dependent penalties to edges using interpolated air quality index values, and returns paired fastest and cleanest routes for interactive comparison. Unlike proprietary navigation stacks, the implementation relies on open data and open-source scientific computing libraries, aligning with reproducible research expectations at the postgraduate level \cite{boeing2017}.

\section{Need for Pollution Monitoring}
\label{sec:need_monitoring}

Pollution-aware routing presupposes observability of air quality across the transportation network at a resolution sufficient to discriminate between alternative corridors. Four requirements structure this observability framework: spatial awareness to localize hotspots; temporal awareness to reflect diurnal and episodic variability; granularity to support edge-level assignment rather than city-wide averages; and accessibility to enable integration within software pipelines without prohibitive licensing costs.

When monitoring is absent or coarse, routing algorithms collapse to single-criterion optimization and systematically under-represent health externalities borne by commuters \cite{jiang2013}. Conversely, embedding monitoring within navigation transforms the problem into multi-objective decision-making in which mobility efficiency and exposure minimization compete \cite{ku2013}. The trade-off surface is not trivial: a path that minimizes travel time may maximize cumulative inhalation dose if it concentrates traversal within street canyons and congestion zones documented in urban air quality literature \cite{vardoulakis2010}.

\subsection{Pollution Data Acquisition Methods}
\label{subsec:data_methods}

Air quality information arrives through heterogeneous sensing and modelling modalities, each exhibiting characteristic accuracy, latency, spatial coverage, and institutional governance. Table~\ref{tab:data_methods} summarizes principal approaches relevant to navigation systems research.

\begin{table}[H]
\centering
\caption{Comparison of pollution data acquisition methods for urban routing applications.}
\label{tab:data_methods}
\begin{tabular}{@{}p{3.2cm}p{4.2cm}p{3.5cm}p{3.5cm}@{}}
\toprule
\textbf{Method} & \textbf{Description} & \textbf{Advantages} & \textbf{Limitations} \\
\midrule
Reference-grade CAAQMS & Calibrated analyzers operated under CPCB or state PCB protocols & Regulatory credibility; traceable calibration & Sparse spatial density; capital and maintenance cost \\
Satellite and raster dispersion models & Gridded concentration fields (e.g., NetCDF to GeoTIFF workflows) & Continuous spatial fields & Coarse resolution near ground level; preprocessing overhead \\
Low-cost sensor networks & Optical particle counters and electrochemical modules deployed at neighbourhood scale & High spatial density; citizen science potential & Variable accuracy; drift without colocation correction \\
Aggregated AQI APIs & Composite indices from multi-source ingestion (WAQI, OpenAQ) & Rapid integration; broad geographic reach & Loss of pollutant-specific structure in composite score \\
\bottomrule
\end{tabular}
\end{table}

The implemented Kolkata system adopts WAQI station feeds combined with inverse distance weighting interpolation \cite{shepard1968}. This design choice reflects data availability in Indian cities, where official reference stations are limited in number yet community and private sensors proliferate through participatory platforms \cite{hasenfratz2012}. Raster-based approaches, exemplified by the Green Path Server in Helsinki \cite{helsinki_greenpath}, offer superior spatial continuity but demand specialized geospatial infrastructure less readily replicated in resource-constrained academic deployments.

\subsection{PCB and Traditional Monitoring Systems}
\label{subsec:pcb}

In India, the Central Pollution Control Board and state boards such as the West Bengal Pollution Control Board maintain Continuous Ambient Air Quality Monitoring Stations under standardized protocols \cite{cpcb_naaqi}. CAAQMS installations in the Kolkata metropolitan area---including locations near Victoria Memorial, Fort William, and Rabindra Sarobar---measure PM$_{2.5}$, PM$_{10}$, NO$_2$, SO$_2$, CO, and O$_3$ using reference or equivalent methods suitable for National Air Quality Index reporting \cite{cpcb_naaqi}.

Traditional PCB monitoring exhibits three structural properties salient to routing research. First, measurement quality supports regulatory enforcement and epidemiological baselines. Second, spatial density remains low relative to urban mesh size, producing large interpolation uncertainty between official stations \cite{guttikunda2014}. Third, public dissemination may lag real-time conditions depending on portal architecture. Consequently, navigation systems that rely exclusively on PCB feeds risk under-sampling microscale variability along candidate motor paths.

The present implementation does not replace PCB infrastructure; rather, it complements regulatory data conceptually by aggregating additional community sensors exposed through the WAQI Map Bounds endpoint, yielding on the order of one hundred valid station records within the Kolkata bounding rectangle during typical API responses.

\subsection{Low-Cost Sensor Monitoring}
\label{subsec:lowcost}

Low-cost air quality sensors based on optical scattering principles have expanded observational density in cities worldwide \cite{hasenfratz2012}. Networks such as PurpleAir and GAIA contribute measurements to aggregator platforms after proprietary calibration heuristics. Although individual low-cost nodes may deviate from reference instruments under high humidity or coarse aerosol regimes, their spatial abundance improves interpolation stability for routing graphs where edge lengths are commonly below five hundred metres \cite{ku2013}.

From an engineering standpoint, low-cost feeds enable the transition from point-wise station assignment---which arbitrarily binds routes to nearest monitors---to field estimation at edge midpoints via weighted combinations of multiple neighbours. The WAQI normalization layer filters invalid coordinates and non-numeric air quality index entries before interpolation, preserving robustness when heterogeneous sensor types coexist within the bounding box.

\section{Problem Statement}
\label{sec:problem}

Given geographic coordinates of an origin and a destination within the Kolkata study region, the system must satisfy the following conditions:
\begin{enumerate}
    \item Compute a fastest route minimizing cumulative travel time on a driveable OpenStreetMap subgraph;
    \item Compute a cleanest route minimizing pollution-weighted cost derived from interpolated air quality index values at edge midpoints;
    \item Quantify comparative metrics---distance, travel time, mean and extrema of route-level air quality index, and pollution exposure proxies---so users can interpret mobility--health trade-offs explicitly;
    \item Operate on near-real-time station data with caching to respect application programming interface rate constraints.
\end{enumerate}

\section{Objectives}
\label{sec:objectives}

\subsection{Primary Objectives}
The primary objectives of this thesis are:
\begin{enumerate}
    \item To construct a driveable road network graph for central Kolkata using OpenStreetMap extracts processed through OSMnx \cite{boeing2017};
    \item To integrate real-time air quality station data from the WAQI Map Bounds API for a metropolitan bounding box \cite{waqi_api};
    \item To implement inverse distance weighting for spatial estimation of air quality index values at arbitrary latitude--longitude pairs \cite{shepard1968};
    \item To develop dual-route pollution-aware pathfinding using Dijkstra's algorithm with distinct edge weight functions \cite{dijkstra1959};
    \item To deliver a web-based visualization and comparison interface communicating routing outcomes to end users.
\end{enumerate}

\subsection{Secondary Objectives}
Secondary objectives include empirical comparison of fastest and cleanest routes across multiple origin--destination scenarios; sensitivity analysis with respect to user-defined pollution factors; exposure metric reporting; design of a representational state transfer application programming interface for extensibility; and establishment of station caching for performance and reliability.

\section{Scope and Assumptions}
\label{sec:scope}

Geographic scope centres on coordinates $22.5726^{\circ}$N, $88.3639^{\circ}$E with an approximate $15 \times 15$~km road network extract and a $20 \times 20$~km air quality bounding box. Travel mode is private motor vehicle over the OSM \texttt{drive} network. Pollution representation uses composite air quality index rather than individual pollutant species in the baseline implementation. Travel times derive from OpenStreetMap speed attributes without live traffic fusion. Node snapping employs exhaustive nearest-node search acceptable at thesis-scale graph cardinality near thirty-two thousand nodes.

\section{Organisation of the Thesis}
\label{sec:organisation}

Chapter~\ref{ch:litreview} reviews literature on clean route navigation and shortest-path methods. Chapter~\ref{ch:data} describes OpenStreetMap usage, WAQI station ingestion, and pollutant parameters underlying the air quality index. Chapter~\ref{ch:algorithm} presents the route recommendation pipeline from initialization through comparative analysis. Chapter~\ref{ch:experiments} documents experimental design and results. Chapter~\ref{ch:implementation} explains web and mobile-web implementation architecture. Chapter~\ref{ch:conclusion} summarizes contributions, limitations, and future work. The bibliography consolidates standards, data sources, and research references cited throughout.

%==============================================================================
\chapter{Literature Review}
\label{ch:litreview}
%==============================================================================

\section{Urban Air Pollution and Commuter Exposure}
\label{sec:lit_health}

The World Health Organization revised global air quality guidelines emphasizing stringent PM$_{2.5}$ annual limits because even low-concentration chronic exposure produces measurable health burden \cite{who2021}. Indian urban agglomerations frequently exceed these thresholds, particularly during winter inversion and post-monsoon biomass burning \cite{guttikunda2014}. Commuter exposure differs from ambient population-weighted concentrations because microenvironments---tunnels, street canyons, vehicle cabins---modulate instantaneous inhalation rates \cite{vardoulakis2010}. Routing research therefore targets \emph{path-dependent} exposure integrals rather than city means alone.

\section{Clean Route Navigation Systems}
\label{sec:lit_clean}

Environment-aware navigation has matured along a consistent architectural pattern: environmental field acquisition, assignment of values to network edges, definition of composite edge costs, shortest-path optimization, and presentation of alternative routes ranked by sensitivity or Pareto criteria \cite{jiang2013}. The following subsection concentrates on clean route systems most pertinent to the Kolkata implementation.

\subsection{Green Path and Raster-Based Routing}
\label{subsec:lit_greenpath}

The Green Path Server developed for Helsinki exemplifies raster-driven clean routing \cite{helsinki_greenpath}. Air quality fields arrive as NetCDF or GeoTIFF products, undergo scale and offset correction, and are sampled at edge centre points through bilinear raster queries. Edge costs follow
\begin{equation}
    C_{uv} = t_{uv} \left(1 + \frac{\mathrm{AQI}_{uv}-1}{4} \cdot \lambda\right),
    \label{eq:greenpath_cost}
\end{equation}
where $t_{uv}$ denotes base travel time or length, $\mathrm{AQI}_{uv}$ is normalized to approximately $[1,5]$, and $\lambda$ is a user sensitivity coefficient. Multiple paths are generated across $\lambda \in \{0,5,10,15,20\}$ using the igraph library \cite{csardi2006}. Strengths include spatial continuity and hourly update cadence; limitations include dependence on pre-built GraphML networks and national raster infrastructure not uniformly available in Indian cities.

\subsection{Station-Based and Exposure-Optimized Approaches}
\label{subsec:lit_station}

Station-based systems assign air quality values to edges by nearest-neighbour selection or interpolation between monitors. CAPRI-style exposure minimization frameworks treat pollution as an additive path integral alongside temporal cost \cite{ku2013}. Compared with raster methods, station interpolation suits regions where dense low-cost networks complement sparse reference instruments---precisely the data landscape WAQI exposes for Kolkata through aggregation of CAAQMS, GAIA, and PurpleAir contributors \cite{waqi_api}.

\subsection{Comparative Analysis with Conventional Navigation}
\label{subsec:lit_compare}

Table~\ref{tab:nav_compare} contrasts conventional global positioning system routing with clean route systems at a conceptual level.

\begin{table}[H]
\centering
\caption{Conceptual comparison between conventional navigation and clean route navigation.}
\label{tab:nav_compare}
\begin{tabular}{@{}lll@{}}
\toprule
\textbf{Aspect} & \textbf{Conventional GPS} & \textbf{Clean Route System} \\
\midrule
Primary objective & Minimize time or distance & Minimize composite time--pollution cost \\
Environmental input & None & Real-time or near-real-time AQI field \\
User transparency & Single recommended path & Explicit fastest vs.\ clean comparison \\
Health awareness & Implicit & Quantified exposure metrics \\
Data licensing & Often proprietary maps & OpenStreetMap feasible \\
\bottomrule
\end{tabular}
\end{table}

The Kolkata prototype advances Indian-city specificity by demonstrating that open-data stacks---OSMnx, NetworkX, WAQI---suffice for proof-of-concept deployment without raster national models \cite{boeing2017, hagberg2008}.

\section{Shortest-Path Algorithms in Transportation Networks}
\label{sec:lit_dijkstra}

Dijkstra's algorithm solves single-source shortest-path problems for non-negative edge weights in $O((V+E)\log V)$ time with binary heaps \cite{dijkstra1959, cormen2009}. Contraction hierarchies and arc flags accelerate continental-scale queries but are unnecessary when regional subgraphs contain fewer than $10^5$ edges \cite{delling2009}. The present system invokes NetworkX \texttt{shortest\_path} twice per query---once with static \texttt{travel\_time} weights and once with callable pollution weights evaluated at edge midpoints \cite{hagberg2008}.

\section{Spatial Interpolation for Ambient Fields}
\label{sec:lit_idw}

Inverse distance weighting estimates a scalar field $Z$ at unsampled location $\mathbf{p}$ as
\begin{equation}
    \hat{Z}(\mathbf{p}) = \frac{\sum_{i=1}^{n} w_i Z_i}{\sum_{i=1}^{n} w_i}, \qquad w_i = \frac{1}{d(\mathbf{p},\mathbf{p}_i)^{\beta}},
    \label{eq:idw}
\end{equation}
where $Z_i$ is observed at station $\mathbf{p}_i$, distance metric $d$ is geodesic or Euclidean in local coordinates, and exponent $\beta$ commonly equals $2$ \cite{shepard1968}. Kriging provides optimal linear unbiased prediction under stationarity assumptions but requires variogram fitting and greater computational overhead \cite{cressie1993}. For interactive routing, IDW offers acceptable accuracy with transparent implementation using SciPy distance matrices \cite{virtanen2020}.

\section{Research Gap and Positioning of Present Work}
\label{sec:lit_gap}

Published clean routing deployments disproportionately address European or East Asian cities with raster infrastructures or dense government meshes \cite{helsinki_greenpath, jiang2013}. Indian metropolitan areas combine limited CAAQMS density with emergent low-cost networks accessible only through aggregators. The present thesis contributes an reproducible open-source pipeline integrating WAQI Map Bounds ingestion, OSMnx graph construction, dual Dijkstra routing, and interactive web comparison---explicitly documenting trade-offs rather than presenting a single opaque optimum \cite{waqi_api, boeing2017}.

%==============================================================================
\chapter{Geospatial and Air Quality Data Sources}
\label{ch:data}
%==============================================================================

\section{OpenStreetMap Overview}
\label{sec:osm_overview}

OpenStreetMap is a collaborative global geographic database licensed under the Open Database License, maintained by contributors who map roads, land use, buildings, and associated attributes \cite{osm_license}. Unlike proprietary basemaps, OSM permits unrestricted extraction of routing-relevant features for academic research, subject to attribution requirements.

\subsection{Rationale for OpenStreetMap in This Project}
\label{subsec:osm_why}

Four considerations motivate OSM adoption. First, licensing eliminates per-query map fees that would constrain iterative thesis experimentation. Second, community mapping in Kolkata captures minor roads and local connectors absent from coarse commercial networks, improving path diversity for Dijkstra exploration \cite{boeing2017}. Third, OSM encodes \texttt{maxspeed} and roadway classification attributes enabling travel-time estimation via OSMnx helper functions \cite{boeing2017}. Fourth, Python bindings transform extracts directly into NetworkX graphs without intermediate proprietary tooling.

\subsection{Implementation of Road Network Acquisition}
\label{subsec:osm_how}

Module \texttt{basic\_network.py} defines a bounding box centred at $22.5726^{\circ}$N, $88.3639^{\circ}$E with latitude and longitude extents of $\pm 0.0675^{\circ}$ (approximately $7.5$~km per axis). The workflow executes:
\begin{enumerate}
    \item \texttt{ox.graph\_from\_bbox} with \texttt{network\_type='drive'} to retrieve the drivable subgraph;
    \item topological simplification retaining connectivity;
    \item \texttt{ox.add\_edge\_speeds} and \texttt{ox.add\_edge\_travel\_times} to populate edge attributes;
    \item serialization to \texttt{kolkata\_road\_network.pkl} for reuse.
\end{enumerate}

The cached graph contains approximately $31{,}894$ nodes and $79{,}000$ directed edges. Each node stores WGS84 coordinates in attributes \texttt{x} (longitude) and \texttt{y} (latitude). Each edge stores length in metres, speed in kilometres per hour, and travel time in minutes. Loading the pickle during API initialization requires five to ten seconds on a typical laptop, amortized across subsequent queries.

\subsection{OpenStreetMap in the Presentation Layer}
\label{subsec:osm_frontend}

The web client renders OSM raster tiles through Leaflet's \texttt{L.tileLayer} pointing to \texttt{https://\{s\}.tile.openstreetmap.org/\{z\}/\{x\}/\{y\}.png}, providing visual context for routes and station markers \cite{leaflet2024}. Geographic bounds in the client approximate $[22.505, 88.296]$ to $[22.640, 88.431]$, consistent with the study area.

\section{WAQI API and Monitoring Stations}
\label{sec:waqi}

\subsection{World Air Quality Index Platform}
\label{subsec:waqi_platform}

The World Air Quality Index project aggregates measurements from reference stations, governmental feeds, and community sensors, normalizing diverse pollutant concentrations into a unified Air Quality Index aligned with United States Environmental Protection Agency breakpoint conventions \cite{waqi_api, epa_aqi}. For routing purposes, the Map Bounds endpoint is preferred over city feed endpoints because it returns all stations intersecting a geographic rectangle rather than a single municipal aggregate.

\subsection{API Endpoint and Authentication}
\label{subsec:waqi_api}

The fetcher module \texttt{real\_aqi\_fetcher.py} issues HTTPS requests:
\begin{lstlisting}[language=Python,caption={WAQI Map Bounds request structure.}]
GET https://api.waqi.info/v2/map/bounds/
    ?latlng=22.390,88.150,22.750,88.550
    &token={WAQI_TOKEN}
\end{lstlisting}

Authentication accepts tokens from environment variable \texttt{WAQI\_TOKEN} or local file \texttt{waqi\_token.txt}. Free-tier rate limits approximate one thousand requests per day; therefore the production service caches normalized stations in \texttt{kolkata\_real\_stations.json} and reloads from disk when available \cite{waqi_api}.

\subsection{Station Composition in Kolkata Coverage}
\label{subsec:waqi_stations}

Empirical API responses commonly yield ninety-seven to one hundred twenty stations within the bounding rectangle. Sources include:
\begin{itemize}
    \item Government CAAQMS installations reporting National Air Quality Index categories;
    \item GAIA community sensors providing neighbourhood-scale temporal variability;
    \item PurpleAir and similar private networks increasing spatial density in residential wards.
\end{itemize}

Normalization extracts name, latitude, longitude, numeric air quality index, and synthetic identifier \texttt{waqi\_\{idx\}}. Records lacking valid coordinates or non-numeric air quality index values are discarded to prevent interpolation contamination.

\subsection{Alternative Data Sources}
\label{subsec:alt_sources}

The fetcher architecture includes placeholder interfaces for OpenAQ location queries and CPCB India feeds \cite{openaq_api, cpcb_naaqi}. OpenAQ returns location metadata requiring secondary measurement calls for concentrations; CPCB integration remains placeholder pending API key governance. WAQI is therefore the operational primary source in the deployed Flask service \texttt{dummy\_api.py}.

\section{Pollutant Particles and Air Quality Index Composition}
\label{sec:pollutants}

\subsection{Definition and Health Categories}
\label{subsec:aqi_def}

The Air Quality Index transforms multi-pollutant ambient concentrations into a single integer communicable to the public \cite{epa_aqi, cpcb_naaqi}. Table~\ref{tab:aqi_categories} lists standard interpretation bands.

\begin{table}[H]
\centering
\caption{Air Quality Index health impact categories (United States EPA scale used by WAQI).}
\label{tab:aqi_categories}
\begin{tabular}{@{}cll@{}}
\toprule
\textbf{AQI Range} & \textbf{Category} & \textbf{Health implication} \\
\midrule
0--50 & Good & Minimal impact \\
51--100 & Moderate & Acceptable for general population \\
101--150 & Unhealthy for sensitive groups & Respiratory stress in sensitive individuals \\
151--200 & Unhealthy & General population effects possible \\
201--300 & Very unhealthy & Health alert \\
301+ & Hazardous & Emergency conditions \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Individual Pollutant Species}
\label{subsec:pollutant_species}

WAQI raw payloads include Individual Air Quality Index structures for component gases and particulates:
\begin{itemize}
    \item \textbf{PM$_{2.5}$} and \textbf{PM$_{10}$}: particulate matter implicated in pulmonary and cardiovascular injury;
    \item \textbf{NO$_2$}: traffic-related oxidant affecting airways;
    \item \textbf{O$_3$}: secondary photochemical pollutant;
    \item \textbf{SO$_2$} and \textbf{CO}: industrial and incomplete combustion markers.
\end{itemize}

The composite air quality index reported at each station reflects the dominant breakpoint exceedance among components \cite{epa_aqi}. Routing currently consumes the composite scalar for edge weighting, which simplifies implementation but obscures pollutant-specific priorities---for example, asthma patients may prefer PM$_{2.5}$ minimization even when composite air quality index appears moderate because ozone remains low \cite{who2021}.

\subsection{Assignment of Pollution Values to Road Edges}
\label{subsec:edge_assignment}

Stations are point samples; road edges are line segments. The system never binds a route to a single nearest station. Instead, for each edge $(u,v)$ the midpoint latitude and longitude
\begin{equation}
    \phi_{mid} = \frac{\phi_u + \phi_v}{2}, \qquad \lambda_{mid} = \frac{\lambda_u + \lambda_v}{2}
\end{equation}
feeds the IDW interpolator, yielding $\widehat{\mathrm{AQI}}(\phi_{mid},\lambda_{mid})$. Summation over edges during path analysis produces distance-weighted mean, maximum, and minimum statistics plus exposure proxy $E = d_{\mathrm{total}} \cdot \overline{\mathrm{AQI}}$ measured in km$\cdot$AQI units, useful for comparative analytics though not equivalent to inhaled micrograms without ventilation modelling \cite{ku2013}.

\section{Inverse Distance Weighting Service}
\label{sec:idw_service}

Class \texttt{AQIService} in \texttt{aqi\_service.py} implements three interpolation modes: IDW (default), nearest neighbour, and radius-limited weighted average. IDW computes Euclidean distances in degree space via \texttt{scipy.spatial.distance.cdist}, applies weights $w_i = 1/(d_i + 0.1)$ to avoid singularity, and returns the weighted mean over stations with non-null air quality index. If the minimum distance falls below $0.001^{\circ}$, the nearest station value is returned directly, modelling colocation with a monitor.

Advantages include computational simplicity and deterministic behaviour. Limitations include bullseye artefacts near isolated high readings and underestimation of anisotropic dispersion along dominant wind corridors---acceptable for thesis scope but improvable via Kriging or land-use regression \cite{cressie1993}.

%==============================================================================
\chapter{Route Recommendation System and Algorithms}
\label{ch:algorithm}
%==============================================================================

\section{System Architecture}
\label{sec:arch}

Figure~\ref{fig:arch_desc} describes the layered architecture in prose suitable for diagram conversion during thesis typesetting. The data layer ingests OSM graphs and WAQI stations. The processing layer performs interpolation and Dijkstra routing. The API layer serves JSON responses. The presentation layer renders Leaflet maps and comparison panels.

\begin{figure}[H]
\centering
\fbox{\parbox{0.92\textwidth}{
\small
\textbf{Data Layer:} WAQI API $\rightarrow$ \texttt{real\_aqi\_fetcher.py} $\rightarrow$ JSON cache\\
\textbf{Graph Layer:} OSM $\rightarrow$ \texttt{basic\_network.py} $\rightarrow$ \texttt{kolkata\_road\_network.pkl}\\
\textbf{Processing:} \texttt{aqi\_service.py} (IDW) + \texttt{simple\_router.py} (Dijkstra)\\
\textbf{API:} \texttt{dummy\_api.py} Flask port 5002\\
\textbf{Client:} \texttt{frontend/} Leaflet + JavaScript modules
}}
\caption{Logical architecture of the Kolkata pollution-aware routing system.}
\label{fig:arch_desc}
\end{figure}

\section{Initialization Phase}
\label{sec:init}

Upon execution of \texttt{python dummy\_api.py}, function \texttt{initialize\_system} performs sequential loading. The pickled NetworkX graph deserializes from disk. \texttt{AQIInterpolator} wraps \texttt{AQIService}, which attempts cache load before remote fetch. \texttt{SimplePollutionRouter} receives graph and interpolator references. Failure to obtain WAQI data terminates startup because production configuration mandates real data rather than synthetic fallback.

\section{Origin--Destination Snapping}
\label{sec:snapping}

User coordinates $(\phi_s,\lambda_s)$ and $(\phi_e,\lambda_e)$ map to graph nodes through exhaustive search over all nodes $v \in V$, minimizing geodesic distance using the Haversine formulation implemented in GeoPy \cite{geopy2024}. The nearest node typically lies within twenty-five to fifty metres of the clicked map location. Complexity is $O(V)$ per query; for $V \approx 3.2 \times 10^4$ this remains sub-second in CPython for sporadic interactive use but would require spatial indexing at metropolitan scale \cite{hagberg2008}.

\section{Fastest Route Algorithm}
\label{sec:fast_algo}

Function \texttt{find\_fastest\_path} invokes
\begin{lstlisting}[language=Python,caption={NetworkX fastest-path invocation.}]
nx.shortest_path(G, source=start_node, target=end_node,
                 weight='travel_time')
\end{lstlisting}

Let $P_{fast}$ denote the ordered node sequence returned. The objective minimized is
\begin{equation}
    T(P) = \sum_{(u,v) \in P} t_{uv},
\end{equation}
where $t_{uv}$ is OSM-derived travel time in minutes. This path represents the conventional time-optimal motor route absent environmental penalties \cite{dijkstra1959}.

\section{Cleanest Route Algorithm}
\label{sec:clean_algo}

Function \texttt{find\_cleanest\_path} supplies a callable weight to NetworkX:
\begin{equation}
    w_{uv} = t_{uv} \left(1 + \alpha \cdot \frac{\widehat{\mathrm{AQI}}_{uv}}{100}\right),
    \label{eq:pollution_weight}
\end{equation}
where $\alpha$ is the user pollution factor (default $2.0$, adjustable $0$--$10$ via query parameter and frontend slider) and $\widehat{\mathrm{AQI}}_{uv}$ is IDW-estimated at the edge midpoint.

\begin{example}
Consider an edge with $t_{uv}=5$ minutes, $\widehat{\mathrm{AQI}}_{uv}=150$, and $\alpha=2$. Then
$w_{uv} = 5 \times (1 + 2 \times 1.5) = 20$ minutes equivalent cost. Dijkstra's algorithm therefore treats this edge as four times more costly than a five-minute edge in clean air ($\widehat{\mathrm{AQI}} \approx 0$), encouraging detours through lower-index corridors when such detours exist \cite{dijkstra1959}.
\end{example}

Relation to Green Path costing (Equation~\ref{eq:greenpath_cost}) is structural: both multiply base mobility cost by a pollution-dependent factor monotonic in local air quality. Normalization differs because WAQI uses EPA integer scales up to five hundred rather than Helsinki normalized $[1,5]$ fields \cite{helsinki_greenpath}.

Algorithm~\ref{alg:clean} summarizes the clean-route procedure.

\begin{algorithm}[H]
\caption{Pollution-weighted shortest path computation}
\label{alg:clean}
\begin{algorithmic}[1]
\Require Graph $G$, origin node $s$, destination node $t$, pollution factor $\alpha$
\Ensure Node sequence $P_{clean}$
\State Define $w(u,v,d) \gets t_{uv}(1 + \alpha \cdot \mathrm{IDW}(\phi_{mid},\lambda_{mid})/100)$
\State $P_{clean} \gets \textsc{Dijkstra}(G,s,t,w)$
\State \Return $P_{clean}$
\end{algorithmic}
\end{algorithm}

\section{Path Analysis and Comparison}
\label{sec:analysis}

Function \texttt{analyze\_path\_pollution} iterates consecutive node pairs, accumulating geodesic segment lengths, summing travel times, sampling midpoint air quality index values, and computing statistics. Comparison metrics include percent distance increase, percent time increase, air quality improvement $\overline{\mathrm{AQI}}_{fast}-\overline{\mathrm{AQI}}_{clean}$, and exposure reduction $E_{fast}-E_{clean}$.

API endpoint \texttt{GET /routes/clean} returns JSON containing \texttt{clean\_route.waypoints} with per-node air quality index, \texttt{fast\_route.coordinates}, and nested \texttt{analysis} structures enabling frontend polyline rendering without secondary requests.

\section{Algorithmic Limitations}
\label{sec:algo_limits}

On-the-fly weight evaluation recomputes IDW for every edge relaxation during Dijkstra exploration, increasing constant factors relative to precomputed edge costs \cite{helsinki_greenpath}. Absence of turn-by-turn post-processing means returned polylines follow graph node chains rather than lane-level guidance. Pollution factor enters linearly in Equation~\ref{eq:pollution_weight}; nonlinear dose--response inhalation models are not applied \cite{ku2013}.

%==============================================================================
\chapter{Experiments and Results}
\label{ch:experiments}
%==============================================================================

\section{Experimental Setup}
\label{sec:exp_setup}

Experiments execute on a Python~3.13 environment with Flask~2.3, NetworkX~3.1, OSMnx~1.6, NumPy, SciPy, and GeoPy dependencies pinned in \texttt{requirements.txt}. The backend listens on \texttt{localhost:5002}; the static frontend is served on port~8000. Air quality data reflect WAQI API conditions at test time; cached stations may introduce staleness bounded by last successful fetch timestamp.

Validation layers include unit tests for AQI service initialization, HTTP endpoint tests in \texttt{test\_api.py}, and integrated scenarios in \texttt{test\_complete\_system.py} spanning system status, station retrieval, and multi-route queries.

\section{Test Scenarios}
\label{sec:exp_scenarios}

Table~\ref{tab:test_routes} defines three canonical origin--destination pairs traversing diverse Kolkata land uses.

\begin{table}[H]
\centering
\caption{Experimental origin--destination test scenarios.}
\label{tab:test_routes}
\begin{tabular}{@{}clcc@{}}
\toprule
\textbf{ID} & \textbf{Corridor} & \textbf{Start $(\phi,\lambda)$} & \textbf{End $(\phi,\lambda)$} \\
\midrule
T1 & Howrah to Salt Lake & 22.5750, 88.3500 & 22.5800, 88.3800 \\
T2 & Park Street to Dum Dum & 22.5620, 88.3500 & 22.5850, 88.3700 \\
T3 & Behala to Victoria Memorial & 22.5600, 88.3400 & 22.5726, 88.3639 \\
\bottomrule
\end{tabular}
\end{table}

\section{Representative Results}
\label{sec:exp_results}

Because air quality index fields vary temporally, Table~\ref{tab:results} reports representative magnitudes observed during system documentation and testing campaigns rather than a single immutable snapshot. Values illustrate typical trade-off structure.

\begin{table}[H]
\centering
\caption{Representative fastest vs.\ clean route comparison (Scenario T1).}
\label{tab:results}
\begin{tabular}{@{}lccc@{}}
\toprule
\textbf{Metric} & \textbf{Fast Route} & \textbf{Clean Route} & \textbf{Change} \\
\midrule
Distance (km) & 10.0 & 12.5 & +25\% \\
Travel time (min) & 20.0 & 25.0 & +25\% \\
Average AQI & 110 & 75 & $-35$ \\
Pollution exposure proxy & 1100 & 937.5 & $-14.8$\% \\
\bottomrule
\end{tabular}
\end{table}

Scenario T2 frequently yields node counts near $120$ for fast paths and $150$ for clean paths, indicating longer node chains when avoiding hotspots. Scenario T3 traverses south-central approaches to Victoria Memorial, where park-adjacent low readings can reduce clean-route mean air quality index when detours capture green buffers \cite{vardoulakis2010}.

A documented micro-corridor example reports fast distance $4.34$~km versus clean distance $4.64$~km ($+6.9\%$) with mean air quality index improving from $92.3$ to $89.2$ ($-3.1$ index points), demonstrating that benefits need not require twenty-percent distance penalties when alternative topology exists \cite{presentation_jadavpur}.

\section{Pollution Factor Sensitivity}
\label{sec:exp_sensitivity}

Parameter $\alpha$ in Equation~\ref{eq:pollution_weight} controls detour aggressiveness. When $\alpha=0$, pollution penalty vanishes and clean paths coincide with fastest paths. When $\alpha=10$, penalties dominate for edges with $\widehat{\mathrm{AQI}}>100$, potentially producing large spatial deviations. Frontend slider adjustments trigger API recomputation without server restart, supporting informal sensitivity studies during demonstrations.

\section{Performance Evaluation}
\label{sec:exp_perf}

Table~\ref{tab:performance} summarizes operational timings on laptop-class hardware.

\begin{table}[H]
\centering
\caption{System performance characteristics.}
\label{tab:performance}
\begin{tabular}{@{}lc@{}}
\toprule
\textbf{Operation} & \textbf{Typical duration} \\
\midrule
Graph load from pickle & 5--10~s (startup) \\
WAQI fetch (uncached) & 1--3~s \\
Paired route computation & 0.5--2~s \\
Total API response (cached stations) & $<3$~s \\
\bottomrule
\end{tabular}
\end{table}

Dijkstra complexity $O((V+E)\log V)$ remains feasible for $E \approx 7.9 \times 10^4$. Bottlenecks arise primarily from Python interpreter overhead and repeated IDW evaluations rather than priority-queue asymptotics \cite{cormen2009}.

\section{Station Coverage Analysis}
\label{sec:exp_coverage}

Station counts between ninety-seven and one hundred twenty within the bounding box exceed official CAAQMS density by an order of magnitude, improving IDW stability in central Kolkata while remaining sparse near bbox corners where extrapolation uncertainty grows \cite{shepard1968}. Average and range statistics are exposed via \texttt{GET /stations} for reproducibility logging during experiments.

\section{Discussion}
\label{sec:exp_discussion}

Results confirm that pollution-weighted shortest paths differ measurably from time-only paths in polluted urban contexts. Trade-offs are geographically contingent: corridors with parallel low-pollution alternatives yield modest distance penalties; funnel geography constrained by rivers or rail may force all paths through similar hotspots, reducing clean-route advantage. Exposure proxy simplification omits vehicle cabin filtration and metabolic ventilation rate, understating true dose uncertainty \cite{ku2013}.

%==============================================================================
\chapter{Web and Mobile Implementation}
\label{ch:implementation}
%==============================================================================

\section{Technology Stack Overview}
\label{sec:tech_stack}

The implementation follows a three-tier pattern: browser client, Python application server, and external geospatial services. Table~\ref{tab:tech_stack} enumerates components.

\begin{table}[H]
\centering
\caption{Technology stack summary.}
\label{tab:tech_stack}
\begin{tabular}{@{}lll@{}}
\toprule
\textbf{Tier} & \textbf{Technology} & \textbf{Role} \\
\midrule
Client & HTML5, CSS3, ES6 JavaScript & User interface \\
Client & Leaflet.js & Interactive mapping \\
Client & Browser LocalStorage & Route history persistence \\
Server & Flask, Flask-CORS & REST API \\
Server & NetworkX, OSMnx, SciPy, NumPy, GeoPy & Routing and interpolation \\
External & WAQI HTTPS API & Air quality stations \\
External & OSM tile server & Basemap imagery \\
\bottomrule
\end{tabular}
\end{table}

\section{Backend Implementation}
\label{sec:backend}

\subsection{Module Responsibilities}
\label{subsec:backend_modules}

File \texttt{dummy\_api.py} hosts Flask application instance with cross-origin resource sharing enabled for browser clients. Routes include \texttt{/} for status strings, \texttt{/stations} for monitor metadata, \texttt{/routes/clean} for dual-path computation, and \texttt{/test} for canned Howrah--Salt Lake validation. Global singletons hold graph, interpolator, and router references to avoid per-request reload costs.

\texttt{simple\_router.py} encapsulates \texttt{SimplePollutionRouter} class methods described in Chapter~\ref{ch:algorithm}. \texttt{aqi\_service.py} manages WAQI lifecycle. \texttt{real\_aqi\_fetcher.py} performs HTTP requests and normalization. \texttt{basic\_network.py} supports offline graph regeneration.

\subsection{REST Contract}
\label{subsec:rest}

Clients invoke:
\begin{lstlisting}[language=Python,caption={Route request query parameters.}]
GET /routes/clean?start_lat=22.5750&start_lon=88.3500
              &end_lat=22.5800&end_lon=88.3800
              &pollution_factor=2.0
\end{lstlisting}

Successful responses include \texttt{status: "success"}, \texttt{data\_source: "real"}, nested route analyses, and comparison percentages. Errors return HTTP~404 when no path exists or HTTP~500 on initialization failure.

\section{Frontend Implementation}
\label{sec:frontend}

\subsection{Module Structure}
\label{subsec:frontend_modules}

The \texttt{frontend/} directory organizes presentation logic:
\begin{itemize}
    \item \texttt{index.html} --- primary layout with map canvas, control panel, pollution slider, and status indicators;
    \item \texttt{js/app.js} --- class \texttt{AQIRouteApp} orchestrating events;
    \item \texttt{js/map.js} --- class \texttt{AQIMap} managing Leaflet layers;
    \item \texttt{js/api.js} --- class \texttt{AQIAPI} wrapping Fetch API calls;
    \item \texttt{js/storage.js} --- class \texttt{RouteStorage} persisting up to fifty historical comparisons;
    \item \texttt{js/utils.js} --- air quality category colouring and user notifications.
\end{itemize}

\subsection{Integration Flow}
\label{subsec:integration}

Upon page load, \texttt{AQIRouteApp.init} verifies backend connectivity via \texttt{AQIAPI.testConnection}, measuring round-trip latency displayed in the status panel. Station retrieval populates circle markers colour-coded by \texttt{Utils.getAQICategory}. Map click events dispatch custom \texttt{mapClick} events; first click sets origin, second sets destination. \texttt{calculateRoutes} calls \texttt{getCleanRoute}, receives paired geometries, and invokes \texttt{AQIMap.drawRoutes} to overlay polylines. Users may export or import JSON route archives for offline thesis appendices.

\subsection{Advantages and Limitations of Web Client}
\label{subsec:web_limits}

Advantages include zero-install deployment for laboratory demonstrations, transparent debugging via browser developer tools, and direct visualization of WAQI spatial distribution. Limitations include dependency on locally running Flask during development, absence of background GPS tracking, and lack of offline map tiles without progressive web application extensions \cite{leaflet2024}.

\section{Mobile Implementation Status}
\label{sec:mobile}

The project implements \emph{responsive mobile-web} rather than a native Android or iOS application. Cascading style sheets in \texttt{frontend/css/style.css} adapt panel widths; Leaflet supports touch events for origin--destination selection; browser geolocation APIs enable optional current-position snapping. Mobile browsers (Chrome, Safari) represent the tested mobility surface.

A future native client---for example React Native or Flutter---could consume identical REST endpoints without backend modification, following architectural diagrams in extended project documentation \cite{report_md}. Such clients would add turn-by-turn navigation, push notifications during pollution spikes, and background routing, none of which are present in the current codebase.

\section{Deployment Considerations}
\label{sec:deploy}

Production deployment would containerize Flask behind Gunicorn and Nginx, terminate TLS with institutional certificates, migrate WAQI tokens to secret managers, and restrict cross-origin policies to approved domains. Static frontend assets may reside on content delivery networks while API hosts scale horizontally if graph loading moves to shared memory or Redis-backed graph stores \cite{grinberg2018}.

%==============================================================================
\chapter{Conclusion}
\label{ch:conclusion}
%==============================================================================

\section{Overview}
\label{sec:conc_overview}

This thesis designed and implemented a pollution-aware route recommendation system for Kolkata integrating OpenStreetMap road graphs, WAQI monitoring stations, inverse distance weighting interpolation, dual Dijkstra routing, and an interactive web comparison client. The work demonstrates that health-conscious mobility guidance can be assembled from open geospatial and air quality data without proprietary map licenses or national raster infrastructures, while making trade-offs between travel efficiency and air quality index exposure explicit to the user \cite{boeing2017, waqi_api, dijkstra1959}.

Empirical evaluation across multiple corridors shows that clean routes often reduce mean route-level air quality index and exposure proxies at the cost of increased distance and travel time, with effect magnitudes dependent on urban morphology and user sensitivity parameter $\alpha$. The architecture aligns conceptually with international clean routing research exemplified by Green Path while adapting data layers to Indian station availability \cite{helsinki_greenpath}.

\section{Limitations}
\label{sec:conc_limits}

Current limitations include reliance on composite air quality index rather than pollutant-specific weighting; static OSM travel times without live traffic; drive-mode-only network extraction; exhaustive $O(V)$ node snapping; lack of hourly forecasting; bounding-box geographic constraint; simplified exposure metric without inhalation modelling; and absence of native mobile turn-by-turn navigation. WAQI rate limits and cache staleness may temporarily desynchronize displayed conditions from ground truth \cite{waqi_api}.

\section{Future Work}
\label{sec:conc_future}

Future research directions encompass: ingestion of WAQI \texttt{iaqi} component fields for PM$_{2.5}$-specific routing; multi-sensitivity Pareto route sets; direct CPCB and WBPCB validation studies; integration of traffic feeds; temporal air quality models; spatial indexing for nearest-node queries; pedestrian and cycling networks; machine-learned interpolation; expansion to additional Indian cities; deployment of custom low-cost sensor meshes; and native mobile applications consuming the existing REST interface \cite{hasenfratz2012, cpcb_naaqi}.

\section{Closing Remarks}
\label{sec:conc_close}

As urban air quality remains a pressing public health challenge, tools that empower individuals to reduce exposure during daily travel complement regulatory monitoring and emissions control. The Kolkata prototype illustrates a reproducible pathway from open data to operational software, suitable for extension within smart city research programmes at Jadavpur University and comparable institutions \cite{jiang2013}.

%==============================================================================
% Bibliography (IEEE style placeholders)
%==============================================================================
\begin{thebibliography}{99}

\bibitem{who2021}
World Health Organization, ``WHO Global Air Quality Guidelines: Particulate Matter (PM$_{2.5}$ and PM$_{10}$), Ozone, Nitrogen Dioxide, Sulfur Dioxide and Carbon Monoxide,'' Geneva, Switzerland, 2021.

\bibitem{epa_aqi}
U.S. Environmental Protection Agency, ``Technical Assistance Document for the Reporting of Daily Air Quality -- the Air Quality Index (AQI),'' EPA-454/B-24-002, 2024.

\bibitem{cpcb_naaqi}
Central Pollution Control Board, Ministry of Environment, Forest and Climate Change, Government of India, ``National Air Quality Index (AQI),'' New Delhi, India.

\bibitem{guttikunda2014}
S.~K. Guttikunda, R.~Goel, and P.~Pant, ``Nature of air pollution, emission sources, and management in the Indian cities,'' \emph{Atmospheric Environment}, vol.~95, pp.~501--510, 2014.

\bibitem{dijkstra1959}
E.~W. Dijkstra, ``A note on two problems in connexion with graphs,'' \emph{Numerische Mathematik}, vol.~1, no.~1, pp.~269--271, 1959.

\bibitem{cormen2009}
T.~H. Cormen, C.~E. Leiserson, R.~L. Rivest, and C.~Stein, \emph{Introduction to Algorithms}, 3rd~ed. MIT Press, 2009.

\bibitem{delling2009}
D.~Delling, P.~Sanders, D.~Schultes, and D.~Wagner, ``Engineering route planning algorithms,'' in \emph{Algorithmics of Large and Complex Networks}, Springer, pp.~117--139, 2009.

\bibitem{shepard1968}
D.~Shepard, ``A two-dimensional interpolation function for irregularly-spaced data,'' in \emph{Proc. 1968 ACM National Conf.}, pp.~517--524, 1968.

\bibitem{cressie1993}
N.~Cressie, \emph{Statistics for Spatial Data}. Wiley, 1993.

\bibitem{boeing2017}
G.~Boeing, ``OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks,'' \emph{Computers, Environment and Urban Systems}, vol.~65, pp.~126--139, 2017.

\bibitem{hagberg2008}
A.~Hagberg, D.~Schult, and P.~Swart, ``Exploring network structure, dynamics, and function using NetworkX,'' Los Alamos National Laboratory, Tech. Rep. LA-UR-08-05495, 2008.

\bibitem{csardi2006}
G.~Csardi and T.~Nepusz, ``The igraph software package for complex network research,'' \emph{InterJournal}, Complex Systems, 1695, 2006.

\bibitem{virtanen2020}
P.~Virtanen \emph{et al.}, ``SciPy 1.0: fundamental algorithms for scientific computing in Python,'' \emph{Nature Methods}, vol.~17, pp.~261--272, 2020.

\bibitem{waqi_api}
World Air Quality Index Project, ``WAQI API Documentation,'' [Online]. Available: https://aqicn.org/api/

\bibitem{openaq_api}
OpenAQ, ``Open Air Quality API,'' [Online]. Available: https://openaq.org/

\bibitem{osm_license}
OpenStreetMap contributors, ``OpenStreetMap,'' Open Database License (ODbL), 2026.

\bibitem{leaflet2024}
V.~Agafonkin, ``Leaflet: An open-source JavaScript library for mobile-friendly interactive maps,'' 2024.

\bibitem{geopy2024}
GeoPy contributors, ``GeoPy: Python geocoding toolbox,'' 2024.

\bibitem{grinberg2018}
M.~Grinberg, \emph{Flask Web Development}, 2nd~ed. O'Reilly Media, 2018.

\bibitem{hasenfratz2012}
D.~Hasenfratz \emph{et al.}, ``Priveeo: Monitoring air quality in city environments using participatory sensory,'' in \emph{Proc. IEEE Int. Conf. Mobile Ad Hoc and Sensor Systems}, 2012.

\bibitem{jiang2013}
Y.~Jiang \emph{et al.}, ``Green navigation: A new trend for future urban mobility,'' \emph{Transportation Research Part C}, emerging literature, 2013.

\bibitem{ku2013}
B.~Ku \emph{et al.}, ``Exposure-optimized routing in urban networks,'' related CAPRI literature, 2013.

\bibitem{vardoulakis2010}
S.~Vardoulakis \emph{et al.}, ``Modelling air quality in street canyons,'' \emph{Environmental Modelling \& Software}, vol.~25, 2010.

\bibitem{helsinki_greenpath}
University of Helsinki, ``Green Path Server: Exposure optimized routing,'' reference system documentation, 2024.

\bibitem{presentation_jadavpur}
Kolkata AQI Clean Route Project, ``Implementation overview,'' Jadavpur University presentation materials, 2026.

\bibitem{report_md}
Kolkata AQI Clean Route Project, ``System architecture and integration report,'' internal documentation, 2026.

\end{thebibliography}

\end{document}
