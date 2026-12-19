import rasterio
from pyproj import Transformer
import numpy as np
from shapely.geometry import shape
from rasterio.transform import rowcol
import json
from pathlib import Path
from shapely.geometry import Point
from shapely.ops import unary_union, transform as transform_geometry
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from rainfall_scenarios import (
    SCENARIOS,
    get_scenario,
    get_custom_scenario
)
from functools import lru_cache

from .route_analysis import (
    build_road_graph,
    map_facilities_to_graph,
    get_facility_routes
)
app = FastAPI(title="FloodLens API")

# Allow requests from the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://flood-lens-iota.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Location of processed geographical datasets
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
@lru_cache(maxsize=1)
def get_routing_data():

    print("Building FloodLens road network...")

    roads_path = DATA_DIR / "roads.geojson"

    impact_data = get_road_impact()

    graph, skipped_counts = build_road_graph(
        roads_path,
        impact_data
    )

    facilities_path = DATA_DIR / "emergency_facilities.geojson"

    mapped_facilities, unmapped_count = map_facilities_to_graph(
        graph,
        facilities_path
    )

    print("Road network ready!")
    print("Graph nodes:", graph.number_of_nodes())
    print("Graph edges:", graph.number_of_edges())
    print("Mapped facilities:", len(mapped_facilities))
    print("Unmapped facilities:", unmapped_count)

    return graph, mapped_facilities

@app.get("/")
def home():
    return {"message": "Welcome to FloodLens API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


def load_geojson(filename: str):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"{filename} not found"
        )

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


@app.get("/api/layers/roads")
def get_roads():
    data = load_geojson("roads.geojson")

    major_road_types = {
        "motorway",
        "trunk",
        "primary",
        "secondary",
        "tertiary",
    }

    filtered_features = []

    for feature in data["features"]:
        properties = feature.get("properties", {})
        tags = properties.get("tags", properties)

        if tags.get("highway") in major_road_types:
            filtered_features.append(feature)

    return {
        "type": "FeatureCollection",
        "features": filtered_features,
    }



@app.get("/api/layers/waterways")
def get_waterways():
    return load_geojson("waterways.geojson")


@app.get("/api/layers/facilities")
def get_facilities():
    return load_geojson("emergency_facilities.geojson")


@app.get("/api/layers/schools")
def get_schools():
    return load_geojson("schools.geojson")
@app.get("/api/rainfall/scenarios")
def rainfall_scenarios():

    return {
        "scenarios": [
            get_scenario(name)
            for name in SCENARIOS
        ]
    }


@app.get("/api/rainfall/scenario/{scenario_name}")
def selected_rainfall_scenario(scenario_name: str):

    try:
        return get_scenario(scenario_name)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.get("/api/rainfall/custom")
def custom_rainfall(
    rainfall_mm: float,
    duration_hours: float = 24
):

    try:
        return get_custom_scenario(
            rainfall_mm,
            duration_hours
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
@app.get("/api/impact/roads")
def get_road_impact():

    roads = get_roads()
    raster_path = DATA_DIR / "mumbai_vulnerability.tif"

    if not raster_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Vulnerability raster not found"
        )

    results = []

    with rasterio.open(raster_path) as src:

        raster = src.read(1)
        valid_mask = src.read_masks(1) > 0
        transform = src.transform
        road_transformer = Transformer.from_crs(
        "EPSG:4326",
        src.crs,
        always_xy=True
)

        for feature in roads["features"]:

            geometry = shape(feature["geometry"])

            # Sample only 10 evenly spaced points per road
            points = [
                geometry.interpolate(i / 9, normalized=True)
                for i in range(10)
            ]

            xs = [point.x for point in points]
            ys = [point.y for point in points]

            projected_xs, projected_ys = road_transformer.transform(
            xs, ys
            )

            rows, cols = rowcol(
                transform,
                projected_xs,
                projected_ys
            )

            values = []

            for row, col in zip(rows, cols):

                if (
                    0 <= row < src.height
                    and 0 <= col < src.width
                    and valid_mask[row, col]
                ):
                    values.append(float(raster[row, col]))

            if not values:
                continue

            average_score = float(np.mean(values))

            if average_score >= 75:
                category = "Very High"
            elif average_score >= 50:
                category = "High"
            elif average_score >= 25:
                category = "Moderate"
            else:
                category = "Low"

            updated_feature = feature.copy()

            updated_feature["properties"] = {
                **feature.get("properties", {}),
                "vulnerability_score": round(average_score, 2),
                "impact_category": category,
            }

            results.append(updated_feature)

    return {
        "type": "FeatureCollection",
        "features": results,
        "total_roads": len(results),
    }


@app.get("/api/analysis/facility-exposure")
def get_facility_exposure():

    road_data = get_road_impact()
    facility_data = get_facilities()

    # Convert both datasets into UTM metres
    transformer = Transformer.from_crs(
        "EPSG:4326",
        "EPSG:32643",
        always_xy=True
    )

    vulnerable_roads = []

    for feature in road_data["features"]:
        category = feature["properties"].get("impact_category")

        if category in {"High", "Very High"}:
            road_geometry = shape(feature["geometry"])

            projected_road = transform_geometry(
                transformer.transform,
                road_geometry
            )

            vulnerable_roads.append(projected_road)

    if not vulnerable_roads:
        raise HTTPException(
            status_code=404,
            detail="No vulnerable roads found"
        )

    vulnerable_road_network = unary_union(vulnerable_roads)

    results = []

    for feature in facility_data["features"]:

        geometry = shape(feature["geometry"])

        # Project facility into the same coordinate system
        x, y = transformer.transform(
            geometry.x,
            geometry.y
        )

        projected_facility = Point(x, y)

        distance = projected_facility.distance(
            vulnerable_road_network
        )

        distance = round(distance, 2)

        if distance <= 100:
            exposure = "Within 100m"
        elif distance <= 250:
            exposure = "100-250m"
        elif distance <= 500:
            exposure = "250-500m"
        else:
            exposure = "Beyond 500m"

        updated_feature = feature.copy()

        updated_feature["properties"] = {
            **feature.get("properties", {}),
            "nearest_vulnerable_road_distance_m": distance,
            "exposure_category": exposure,
        }

        results.append(updated_feature)

    distances = [
        f["properties"]["nearest_vulnerable_road_distance_m"]
        for f in results
    ]

    summary = {
        "total_facilities": len(results),
        "within_100m": sum(d <= 100 for d in distances),
        "within_250m": sum(d <= 250 for d in distances),
        "within_500m": sum(d <= 500 for d in distances),
        "beyond_500m": sum(d > 500 for d in distances),
    }

    return {
        "type": "FeatureCollection",
        "summary": summary,
        "features": results,
    }
@app.get("/api/analysis/route-facilities")
def get_route_facilities():

    graph, mapped_facilities = get_routing_data()

    return {
        "total_facilities": len(mapped_facilities),
        "facilities": [
            {
                "id": facility["id"],
                "name": facility["name"],
                "category": facility["category"],
                "coordinates": facility["coordinates"],
                "snapping_distance_m": facility["snapping_distance_m"]
            }
            for facility in mapped_facilities
        ]
    }
from pydantic import BaseModel


class RouteRequest(BaseModel):
    start_facility_id: str
    destination_facility_id: str


@app.post("/api/analysis/routes")
def calculate_facility_routes(request: RouteRequest):

    graph, mapped_facilities = get_routing_data()

    result = get_facility_routes(
        graph,
        mapped_facilities,
        request.start_facility_id,
        request.destination_facility_id
    )

    if "error" in result:
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

    def get_route_coordinates(route):

        return [
            [lon, lat]
            for lon, lat in route["nodes"]
        ]

    return {
        "start_facility": {
            "id": result["start_facility"]["id"],
            "name": result["start_facility"]["name"]
        },
        "destination_facility": {
            "id": result["destination_facility"]["id"],
            "name": result["destination_facility"]["name"]
        },
        "shortest_route": {
            "coordinates": get_route_coordinates(
                result["shortest_route"]
            ),
            "distance_m": result["shortest_route"]["distance_m"],
            "vulnerable_percentage": result["shortest_route"]["vulnerable_percentage"],
            "unassessed_percentage": result["shortest_route"]["unassessed_percentage"]
        },
        "risk_averse_route": {
            "coordinates": get_route_coordinates(
                result["risk_averse_route"]
            ),
            "distance_m": result["risk_averse_route"]["distance_m"],
            "vulnerable_percentage": result["risk_averse_route"]["vulnerable_percentage"],
            "unassessed_percentage": result["risk_averse_route"]["unassessed_percentage"],
            "additional_distance_m": result["risk_averse_route"]["additional_distance_m"]
        }
    }