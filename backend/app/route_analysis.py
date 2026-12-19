
import json
import networkx as nx

from pathlib import Path
from pyproj import Transformer
from scipy.spatial import cKDTree


# Project Mumbai coordinates into metres for accurate distance calculation.
transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32643",
    always_xy=True
)

# Road classes that are not suitable for normal vehicle routing.
EXCLUDED_HIGHWAY_TYPES = {
    "footway",
    "steps",
    "path",
    "pedestrian",
    "cycleway",
    "corridor",
    "construction",
    "proposed",
    "track"
}

# Conservatively exclude roads with explicit access restrictions.
RESTRICTED_ACCESS = {
    "private",
    "no",
    "military",
    "permit",
    "customers"
}


def build_road_graph(roads_path, impact_data):
    """
    Build a directed road graph from OSM road geometries.

    Roads with vulnerability scores are marked as assessed.
    Other roads remain unassessed, not safe.
    """

    with open(roads_path, "r", encoding="utf-8") as file:
        roads_data = json.load(file)

    # Match vulnerability information using the OSM road ID.
    impact_by_id = {
        str(feature["properties"].get("@id")): feature["properties"]
        for feature in impact_data.get("features", [])
        if feature.get("properties", {}).get("@id") is not None
    }

    graph = nx.MultiDiGraph()

    skipped = {
        "invalid_geometry": 0,
        "excluded_highway": 0,
        "restricted_access": 0
    }

    for feature in roads_data.get("features", []):

        properties = feature.get("properties", {})
        geometry = feature.get("geometry")

        # Only process LineStrings.
        if not geometry or geometry.get("type") != "LineString":
            skipped["invalid_geometry"] += 1
            continue

        highway = properties.get("highway")

        if not highway or highway in EXCLUDED_HIGHWAY_TYPES:
            skipped["excluded_highway"] += 1
            continue

        access = properties.get("access")

        if access in RESTRICTED_ACCESS:
            skipped["restricted_access"] += 1
            continue

        coordinates = geometry.get("coordinates", [])

        if len(coordinates) < 2:
            skipped["invalid_geometry"] += 1
            continue

        road_id = str(properties.get("@id", "unknown"))

        # Attach vulnerability information when available.
        impact = impact_by_id.get(road_id, {})

        assessed = bool(impact)

        vulnerability_score = (
            impact.get("vulnerability_score")
            if assessed else None
        )

        impact_category = (
            impact.get("impact_category")
            if assessed else "Unassessed"
        )

        # Determine road direction.
        oneway = str(properties.get("oneway", "")).lower()

        reverse_only = oneway == "-1"
        one_direction = oneway in {"yes", "true", "1", "-1"}

        # Convert each road coordinate into a graph node.
        nodes = [
            (round(coord[0], 6), round(coord[1], 6))
            for coord in coordinates
        ]

        # Calculate the distance of each road segment.
        for index in range(len(nodes) - 1):

            start = nodes[index]
            end = nodes[index + 1]

            x1, y1 = transformer.transform(start[0], start[1])
            x2, y2 = transformer.transform(end[0], end[1])

            distance_m = (
                (x2 - x1) ** 2 + (y2 - y1) ** 2
            ) ** 0.5

            if distance_m <= 0:
                continue

            edge_data = {
                "road_id": road_id,
                "road_name": properties.get("name", "Unnamed road"),
                "highway": highway,
                "length_m": distance_m,
                "vulnerability_score": vulnerability_score,
                "impact_category": impact_category,
                "assessed": assessed
            }

            # Respect OSM one-way direction.
            if reverse_only:
                graph.add_edge(end, start, **edge_data)

            elif one_direction:
                graph.add_edge(start, end, **edge_data)

            else:
                graph.add_edge(start, end, **edge_data)
                graph.add_edge(end, start, **edge_data)

    return graph, skipped



def calculate_route(graph, start, destination, avoid_vulnerable=False):
    """
    Calculate a shortest-distance or risk-averse route.

    Risk-averse routing penalizes High and Very High roads
    instead of completely removing them.
    """

    routing_graph = graph.copy()

    for u, v, key, data in routing_graph.edges(
        keys=True,
        data=True
    ):

        multiplier = 1

        if avoid_vulnerable:
            category = data.get("impact_category")

            if category == "High":
                multiplier = 3

            elif category == "Very High":
                multiplier = 6

        data["routing_cost"] = data["length_m"] * multiplier

    try:
        route = nx.shortest_path(
            routing_graph,
            source=start,
            target=destination,
            weight=(
                "routing_cost"
                if avoid_vulnerable
                else "length_m"
            )
        )

    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None

    total_distance = 0
    high_distance = 0
    very_high_distance = 0
    unassessed_distance = 0
    assessed_distance = 0

    for u, v in zip(route[:-1], route[1:]):

        edges = routing_graph.get_edge_data(u, v)

        edge = min(
            edges.values(),
            key=lambda item: item["length_m"]
        )

        distance = edge["length_m"]
        total_distance += distance

        category = edge["impact_category"]

        if category == "High":
            high_distance += distance

        elif category == "Very High":
            very_high_distance += distance

        if edge["assessed"]:
            assessed_distance += distance
        else:
            unassessed_distance += distance

    vulnerable_distance = high_distance + very_high_distance

    return {
    "nodes": route,

    "distance_m": round(total_distance, 2),

    "high_distance_m": round(high_distance, 2),

    "very_high_distance_m": round(very_high_distance, 2),

    "vulnerable_distance_m": round(vulnerable_distance, 2),

    "assessed_distance_m": round(assessed_distance, 2),

    "unassessed_distance_m": round(unassessed_distance, 2),

    "vulnerable_percentage": round(
        vulnerable_distance / total_distance * 100, 2
    ) if total_distance else 0,

    "unassessed_percentage": round(
        unassessed_distance / total_distance * 100, 2
    ) if total_distance else 0,

    "additional_distance_m": None,

    "routing_strategy": (
        "Risk-averse" if avoid_vulnerable else "Shortest distance"
    )
}
def map_facilities_to_graph(graph, facilities_path, max_distance=500):

    with open(facilities_path, "r", encoding="utf-8") as file:
        facilities_data = json.load(file)

    # Get all graph nodes and convert them to projected coordinates
    nodes = list(graph.nodes)

    projected_nodes = []

    for node in nodes:
        lon, lat = node

        x, y = transformer.transform(lon, lat)
        projected_nodes.append([x, y])

    # Build spatial index
    tree = cKDTree(projected_nodes)

    mapped_facilities = []
    unmapped_count = 0

    for feature in facilities_data["features"]:

        properties = feature["properties"]
        coordinates = feature["geometry"]["coordinates"]

        lon, lat = coordinates

        facility_x, facility_y = transformer.transform(lon, lat)

        distance, index = tree.query(
            [facility_x, facility_y]
        )

        if distance > max_distance:
            unmapped_count += 1
            continue

        mapped_facilities.append({
            "id": properties.get("@id"),
            "name": properties.get("name") or "Unnamed facility",
            "category": properties.get("amenity", "unknown"),
            "coordinates": [lon, lat],
            "graph_node": nodes[index],
            "snapping_distance_m": round(float(distance), 2)
        })

    return mapped_facilities, unmapped_count
def get_facility_routes(
    graph,
    mapped_facilities,
    start_facility_id,
    destination_facility_id
):
    facilities_by_id = {
        facility["id"]: facility
        for facility in mapped_facilities
    }

    start_facility = facilities_by_id.get(start_facility_id)
    destination_facility = facilities_by_id.get(destination_facility_id)

    if not start_facility or not destination_facility:
        return {
            "error": "Invalid start or destination facility ID"
        }

    start_node = start_facility["graph_node"]
    destination_node = destination_facility["graph_node"]

    shortest_route = calculate_route(
        graph,
        start_node,
        destination_node,
        avoid_vulnerable=False
    )

    risk_averse_route = calculate_route(
        graph,
        start_node,
        destination_node,
        avoid_vulnerable=True
    )

    if not shortest_route or not risk_averse_route:
        return {
            "error": "No route found between the selected facilities"
        }

    additional_distance = (
        risk_averse_route["distance_m"]
        - shortest_route["distance_m"]
    )

    risk_averse_route["additional_distance_m"] = round(
        additional_distance, 2
    )

    return {
        "start_facility": start_facility,
        "destination_facility": destination_facility,
        "shortest_route": shortest_route,
        "risk_averse_route": risk_averse_route
    }

if __name__ == "__main__":

    from pathlib import Path

    backend_dir = Path(__file__).resolve().parent.parent

    roads_path = (
        backend_dir / "data" / "processed" / "roads.geojson"
    )

    # Get vulnerability data from the running FloodLens API.
    import urllib.request

    api_url = "http://127.0.0.1:8000/api/impact/roads"

    with urllib.request.urlopen(api_url) as response:
        impact_data = json.loads(response.read().decode("utf-8"))

    print("Loading Mumbai road network...")

    graph, skipped = build_road_graph(
        roads_path,
        impact_data
    )
    facilities_path = backend_dir / "data" / "processed" / "emergency_facilities.geojson"

    mapped_facilities, unmapped_count = map_facilities_to_graph(
        graph,
        facilities_path
    )
    
    distances = sorted(
        facility["snapping_distance_m"]
        for facility in mapped_facilities
    )
    
    print("\nFACILITY-TO-ROAD MAPPING")
    print("------------------------")
    print("Total facilities:", len(mapped_facilities) + unmapped_count)
    print("Successfully mapped:", len(mapped_facilities))
    print("Unmapped:", unmapped_count)
    
    if distances:
        print("Minimum snapping distance:", distances[0], "m")
        print("Median snapping distance:", distances[len(distances) // 2], "m")
        print("Maximum snapping distance:", distances[-1], "m")
    
    print("\nFIRST 10 MAPPED FACILITIES")
    
    for facility in mapped_facilities[:10]:
        print(
            facility["name"],
            "|",
            facility["category"],
            "|",
            facility["snapping_distance_m"],
            "m"
        )
    
        print("\nROAD GRAPH SUMMARY")
        print("------------------")
        print("Nodes:", graph.number_of_nodes())
        print("Directed edges:", graph.number_of_edges())
        print("Connected components:", nx.number_weakly_connected_components(graph))
        print("Skipped roads:", skipped)
    
        assessed_edges = sum(
            1 for _, _, data in graph.edges(data=True)
            if data["assessed"]
        )
    
        unassessed_edges = graph.number_of_edges() - assessed_edges
    
        print("Assessed edges:", assessed_edges)
        print("Unassessed edges:", unassessed_edges)
    
        # Inspect disconnected road network components.
        components = list(nx.weakly_connected_components(graph))
    
        component_sizes = sorted(
            [len(component) for component in components],
            reverse=True
        )
    
        print("\nCONNECTIVITY ANALYSIS")
        print("---------------------")
        print("Total components:", len(component_sizes))
        print("Largest component:", component_sizes[0])
        print("Top 10 component sizes:", component_sizes[:10])
        print(
            "Components with fewer than 5 nodes:",
            sum(1 for size in component_sizes if size < 5)
        )
        print(
            "Nodes in largest component (%):",
            round(component_sizes[0] / graph.number_of_nodes() * 100, 2)
        )
    
        # Test shortest-route calculation.
        largest_component = max(
            nx.weakly_connected_components(graph),
            key=len
        )
    
        test_nodes = list(largest_component)
    
        start = test_nodes[0]
        destination = test_nodes[len(test_nodes) // 2]
    
        print("\nROUTE CALCULATION TEST")
        print("----------------------")
        print("Start:", start)
        print("Destination:", destination)
    
        normal_route = calculate_route(
            graph,
            start,
            destination
        )
    
        alternative_route = calculate_route(
            graph,
            start,
            destination,
            avoid_vulnerable=True
        )
        if normal_route and alternative_route:
        
            additional_distance = (
                alternative_route["distance_m"]
                - normal_route["distance_m"]
            )
        
            alternative_route["additional_distance_m"] = round(
                additional_distance, 2
            )
        
            print("\nROUTE COMPARISON")
            print("----------------")
        
            print(
                "Shortest distance:",
                normal_route["distance_m"], "m"
            )
        
            print(
                "Risk-averse distance:",
                alternative_route["distance_m"], "m"
            )
        
            print(
                "Additional distance:",
                alternative_route["additional_distance_m"], "m"
            )
        
            print(
                "Shortest route vulnerable exposure:",
                normal_route["vulnerable_percentage"], "%"
            )
        
        print(
            "Risk-averse route vulnerable exposure:",
            alternative_route["vulnerable_percentage"], "%"
        )
    
        print(
            "Risk-averse unassessed portion:",
            alternative_route["unassessed_percentage"], "%"
        )
    
        print("\nSHORTEST ROUTE:")
        print(normal_route)
    
        print("\nALTERNATIVE ROUTE:")
        print(alternative_route)
        print("\nFACILITY ROUTE TEST")
        print("-------------------")
        
        result = get_facility_routes(
            graph,
            mapped_facilities,
            "node/245660676",
            "node/1347550460"
        )
        
        if "error" in result:
            print(result["error"])
        
        else:
            print(
                "Start:",
                result["start_facility"]["name"]
            )
        
            print(
                "Destination:",
                result["destination_facility"]["name"]
            )
        
            print("\nSHORTEST ROUTE")
            print("Distance:", result["shortest_route"]["distance_m"], "m")
            print(
                "Vulnerable exposure:",
                result["shortest_route"]["vulnerable_percentage"],
                "%"
            )
        
            print("\nRISK-AVERSE ROUTE")
            print("Distance:", result["risk_averse_route"]["distance_m"], "m")
            print(
                "Vulnerable exposure:",
                result["risk_averse_route"]["vulnerable_percentage"],
                "%"
            )
            print(
                "Unassessed portion:",
                result["risk_averse_route"]["unassessed_percentage"],
                "%"
            )
            print(
                "Additional distance:",
                result["risk_averse_route"]["additional_distance_m"],
                "m"
            )