
import { useEffect, useState } from "react";
import {
    GeoJSON,
    LayersControl,
} from "react-leaflet";
import L from "leaflet";

const API_URL = "http://127.0.0.1:8000";

const facilityTypes = [
    "Hospital",
    "Clinic",
    "Fire Station",
    "Other",
];

function getCategory(feature) {
    const p = feature.properties || {};
    const amenity = p.amenity || p.tags?.amenity;
    const healthcare = p.healthcare || p.tags?.healthcare;
    const emergency = p.emergency || p.tags?.emergency;

    if (amenity === "hospital" || healthcare === "hospital") {
        return "Hospital";
    }

    if (amenity === "clinic" || healthcare === "clinic") {
        return "Clinic";
    }

    if (amenity === "fire_station" || emergency === "fire_station") {
        return "Fire Station";
    }

    return "Other";
}

function MapLayers() {
    const [waterways, setWaterways] = useState(null);
    const [facilities, setFacilities] = useState(null);
    const [roads, setRoads] = useState(null);
    const [impactRoads, setImpactRoads] = useState(null);
    const [selectedTypes, setSelectedTypes] = useState(facilityTypes);

    useEffect(() => {
        fetch(`${API_URL}/api/impact/roads`)
            .then(response => {
                if (!response.ok) {
                    throw new Error("Failed to load road impact");
                }
                return response.json();
            })
            .then(setImpactRoads)
            .catch(error => console.error("Road Impact:", error));
        fetch(`${API_URL}/api/layers/waterways`)
            .then(response => response.json())
            .then(setWaterways)
            .catch(error => console.error("Waterways:", error));

        fetch(`${API_URL}/api/analysis/facility-exposure`)
            .then(response => response.json())
            .then(setFacilities)
            .catch(error => console.error("Facilities:", error));

        fetch(`${API_URL}/api/layers/roads`)
            .then(response => response.json())
            .then(setRoads)
            .catch(error => console.error("Roads:", error));
    }, []);

    const toggleType = (type) => {
        setSelectedTypes(current =>
            current.includes(type)
                ? current.filter(item => item !== type)
                : [...current, type]
        );
    };

    const filteredFacilities = facilities
        ? {
            ...facilities,
            features: facilities.features.filter(feature =>
                selectedTypes.includes(getCategory(feature))
            ),
        }
        : null;
    const impactSummary = impactRoads
        ? impactRoads.features.reduce(
            (summary, feature) => {
                const category =
                    feature.properties?.impact_category;

                if (category in summary) {
                    summary[category]++;
                }

                return summary;
            },
            {
                "Low": 0,
                "Moderate": 0,
                "High": 0,
                "Very High": 0,
            }
        )
        : null;
    return (
        <>
            <LayersControl position="topright">
                {impactRoads && (
                    <LayersControl.Overlay
                        checked={false}
                        name="Road Vulnerability Impact"
                    >
                        <GeoJSON
                            data={impactRoads}
                            style={feature => {
                                const category =
                                    feature.properties?.impact_category;

                                const colors = {
                                    "Low": "#16A34A",
                                    "Moderate": "#EAB308",
                                    "High": "#F97316",
                                    "Very High": "#DC2626",
                                };

                                return {
                                    color: colors[category] || "#64748B",
                                    weight: 4,
                                    opacity: 0.9,
                                };
                            }}
                            onEachFeature={(feature, layer) => {
                                const p = feature.properties || {};

                                layer.bindPopup(`
                    <div>
                        <h3>Road Vulnerability Assessment</h3>
                        <p><b>Category:</b> ${p.impact_category || "Unknown"}</p>
                        <p><b>Vulnerability Score:</b> ${p.vulnerability_score ?? "N/A"}/100</p>
                        <small>Estimated terrain-based exposure</small>
                    </div>
                `);
                            }}
                        />
                    </LayersControl.Overlay>
                )}

                {roads && (
                    <LayersControl.Overlay checked name="Major Roads">
                        <GeoJSON
                            data={roads}
                            style={{ color: "#D946EF", weight: 3 }}
                        />
                    </LayersControl.Overlay>
                )}

                {waterways && (
                    <LayersControl.Overlay checked name="Waterways">
                        <GeoJSON
                            data={waterways}
                            style={{
                                color: "#00AEEF",
                                weight: 3,
                                fillColor: "#00AEEF",
                                fillOpacity: 0.3,
                            }}
                        />
                    </LayersControl.Overlay>
                )}

                {filteredFacilities && (
                    <LayersControl.Overlay
                        checked
                        name="Emergency Facilities"
                    >
                        <GeoJSON
                            key={`${selectedTypes.join("-")}-exposure`}
                            data={filteredFacilities}
                            pointToLayer={(feature, latlng) => {
                                const exposure =
                                    feature.properties?.exposure_category;

                                const colors = {
                                    "Within 100m": "#DC2626",
                                    "100-250m": "#F97316",
                                    "250-500m": "#EAB308",
                                    "Beyond 500m": "#16A34A",
                                };

                                return L.circleMarker(latlng, {
                                    radius: 6,
                                    color: "#ffffff",
                                    fillColor: colors[exposure] || "#6B7280",
                                    fillOpacity: 0.95,
                                    weight: 1,
                                });
                            }}
                            onEachFeature={(feature, layer) => {
                                const p = feature.properties || {};

                                const name =
                                    p.name ||
                                    p.tags?.name ||
                                    "Unnamed facility";

                                const category = getCategory(feature);

                                const address =
                                    p["addr:full"] ||
                                    p.address ||
                                    "Address not available";

                                const escapeHTML = value =>
                                    String(value).replace(
                                        /[&<>"']/g,
                                        char => ({
                                            "&": "&amp;",
                                            "<": "&lt;",
                                            ">": "&gt;",
                                            '"': "&quot;",
                                            "'": "&#39;",
                                        })[char]
                                    );

                                layer.bindPopup(`
                                    <div style="min-width:180px">
                                        <h3>${escapeHTML(name)}</h3>
                                        <p><b>Category:</b> ${escapeHTML(category)}</p>
                                        <p><b>Address:</b> ${escapeHTML(address)}</p>
<p>
    <b>Nearest vulnerable road:</b>
    ${escapeHTML(
                                    p.nearest_vulnerable_road_distance_m ?? "N/A"
                                )} m
</p>
<p>
    <b>Exposure:</b>
    ${escapeHTML(p.exposure_category || "Unknown")}
</p>
<small>Source: OpenStreetMap</small>
                                    </div>
                                `);
                            }}
                        />
                    </LayersControl.Overlay>
                )}

            </LayersControl>
            {/* Road Impact Summary */}
            {impactSummary && (
                <div
                    style={{
                        position: "absolute",
                        top: "80px",
                        left: "10px",
                        zIndex: 1000,
                        background: "white",
                        color: "#1f2937",
                        padding: "14px",
                        borderRadius: "8px",
                        boxShadow: "0 2px 10px rgba(0,0,0,0.2)",
                        minWidth: "175px",
                    }}
                >
                    <h4 style={{ margin: "0 0 12px" }}>
                        Road Impact Summary
                    </h4>

                    {[
                        { name: "Low", color: "#16A34A" },
                        { name: "Moderate", color: "#EAB308" },
                        { name: "High", color: "#F97316" },
                        { name: "Very High", color: "#DC2626" },
                    ].map(item => (
                        <div
                            key={item.name}
                            style={{
                                display: "flex",
                                alignItems: "center",
                                justifyContent: "space-between",
                                gap: "15px",
                                margin: "9px 0",
                                fontSize: "13px",
                            }}
                        >
                            <span style={{
                                display: "flex",
                                alignItems: "center",
                                gap: "7px",
                            }}>
                                <span
                                    style={{
                                        width: "11px",
                                        height: "11px",
                                        borderRadius: "50%",
                                        background: item.color,
                                    }}
                                />
                                {item.name}
                            </span>

                            <b>{impactSummary[item.name]}</b>
                        </div>
                    ))}

                    <hr />

                    <div style={{
                        display: "flex",
                        justifyContent: "space-between",
                        fontSize: "13px",
                    }}>
                        <b>Total Roads</b>
                        <b>
                            {Object.values(impactSummary).reduce(
                                (a, b) => a + b, 0
                            )}
                        </b>
                    </div>
                </div>
            )}
            {/* Facility filter panel */}
            <div
                style={{
                    position: "absolute",
                    top: "80px",
                    right: "10px",
                    zIndex: 1000,
                    background: "white",
                    color: "#1f2937",
                    padding: "14px",
                    borderRadius: "8px",
                    boxShadow: "0 2px 10px rgba(0,0,0,0.2)",
                    minWidth: "175px",
                }}
            >
                <h4 style={{ margin: "0 0 10px" }}>
                    Facility Filters
                </h4>

                {facilityTypes.map(type => (
                    <label
                        key={type}
                        style={{
                            display: "flex",
                            alignItems: "center",
                            gap: "8px",
                            margin: "9px 0",
                            fontSize: "13px",
                            cursor: "pointer",
                        }}
                    >
                        <input
                            type="checkbox"
                            checked={selectedTypes.includes(type)}
                            onChange={() => toggleType(type)}
                        />
                        {type}
                    </label>
                ))}

                <button
                    onClick={() => setSelectedTypes(facilityTypes)}
                    style={{
                        marginTop: "8px",
                        padding: "6px 10px",
                        cursor: "pointer",
                    }}
                >
                    Show All
                </button>
            </div>
        </>
    );
}

export default MapLayers;
