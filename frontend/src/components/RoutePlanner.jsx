
import { useEffect, useState } from "react";

const API_URL = "http://127.0.0.1:8000";

function RoutePlanner({ onRouteCalculated }) {
    const [facilities, setFacilities] = useState([]);
    const [startId, setStartId] = useState("");
    const [destinationId, setDestinationId] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [routeResult, setRouteResult] = useState(null);

    useEffect(() => {
        fetch(`${API_URL}/api/analysis/route-facilities`)
            .then(response => {
                if (!response.ok) {
                    throw new Error("Could not load facilities");
                }
                return response.json();
            })
            .then(data => setFacilities(data.facilities))
            .catch(error => setError(error.message));
    }, []);


    async function calculateRoutes() {
        if (!startId || !destinationId) {
            setError("Please select both facilities.");
            return;
        }

        if (startId === destinationId) {
            setError("Start and destination must be different.");
            return;
        }

        setLoading(true);
        setError("");
        setRouteResult(null);

        try {
            const response = await fetch(
                `${API_URL}/api/analysis/routes`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        start_facility_id: startId,
                        destination_facility_id: destinationId,
                    }),
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Route calculation failed");
            }

            setRouteResult(data);

            if (onRouteCalculated) {
                const startFacility = facilities.find(
                    facility => facility.id === startId
                );

                const destinationFacility = facilities.find(
                    facility => facility.id === destinationId
                );

                onRouteCalculated({
                    ...data,
                    startCoordinates: startFacility.coordinates,
                    destinationCoordinates: destinationFacility.coordinates,
                });
            }

        } catch (error) {
            setError(error.message);
        } finally {
            setLoading(false);
        }
    }


    function formatDistance(distance) {
        return `${(distance / 1000).toFixed(2)} km`;
    }

    return (
        <div style={{
            background: "#ffffff",
            padding: "20px",
            borderRadius: "12px",
            marginBottom: "20px",
            boxShadow: "0 2px 10px rgba(0,0,0,0.06)",
            color: "#1f2937",
        }}>
            <h2>Emergency Route Planner</h2>

            <p>
                Compare the shortest route with a route that
                prioritizes avoiding vulnerable roads.
            </p>

            <div style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                gap: "15px",
            }}>
                <div>
                    <label>Starting Facility</label>
                    <select
                        value={startId}
                        onChange={e => setStartId(e.target.value)}
                        style={{ width: "100%", padding: "10px", marginTop: "6px" }}
                    >
                        <option value="">Select starting facility</option>
                        {facilities.map(facility => (
                            <option key={facility.id} value={facility.id}>
                                {facility.name} ({facility.category})
                            </option>
                        ))}
                    </select>
                </div>

                <div>
                    <label>Destination Facility</label>
                    <select
                        value={destinationId}
                        onChange={e => setDestinationId(e.target.value)}
                        style={{ width: "100%", padding: "10px", marginTop: "6px" }}
                    >
                        <option value="">Select destination facility</option>
                        {facilities.map(facility => (
                            <option key={facility.id} value={facility.id}>
                                {facility.name} ({facility.category})
                            </option>
                        ))}
                    </select>
                </div>
            </div>

            <button
                onClick={calculateRoutes}
                disabled={loading || facilities.length === 0}
                style={{
                    marginTop: "16px",
                    padding: "11px 20px",
                    background: "#2563eb",
                    color: "white",
                    border: "none",
                    borderRadius: "7px",
                    cursor: "pointer",
                }}
            >
                {loading ? "Calculating Routes..." : "Calculate Routes"}
            </button>

            {facilities.length === 0 && !error && (
                <p>Loading emergency facilities...</p>
            )}

            {error && (
                <p style={{ color: "#dc2626" }}>{error}</p>
            )}

            {routeResult && (
                <div style={{ marginTop: "20px" }}>
                    <h3>
                        {routeResult.start_facility.name} →{" "}
                        {routeResult.destination_facility.name}
                    </h3>

                    <div style={{
                        display: "grid",
                        gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
                        gap: "15px",
                    }}>
                        {[
                            {
                                title: "Shortest Route",
                                data: routeResult.shortest_route,
                                color: "#2563eb",
                            },
                            {
                                title: "Risk-Averse Route",
                                data: routeResult.risk_averse_route,
                                color: "#16a34a",
                            },
                        ].map(route => (
                            <div
                                key={route.title}
                                style={{
                                    border: `2px solid ${route.color}`,
                                    borderRadius: "9px",
                                    padding: "15px",
                                }}
                            >
                                <h3 style={{ color: route.color }}>
                                    {route.title}
                                </h3>

                                <p>
                                    <b>Distance:</b>{" "}
                                    {formatDistance(route.data.distance_m)}
                                </p>

                                <p>
                                    <b>Vulnerable roads:</b>{" "}
                                    {route.data.vulnerable_percentage}%
                                </p>

                                <p>
                                    <b>Unassessed roads:</b>{" "}
                                    {route.data.unassessed_percentage}%
                                </p>

                                {route.data.additional_distance_m != null && (
                                    <p>
                                        <b>Additional distance:</b>{" "}
                                        {formatDistance(route.data.additional_distance_m)}
                                    </p>
                                )}
                            </div>
                        ))}
                    </div>

                    <p style={{ fontSize: "13px", color: "#64748b" }}>
                        These routes are comparative estimates based on
                        available road vulnerability data. Unassessed roads
                        are not confirmed safe or passable.
                    </p>
                </div>
            )}
        </div>
    );
}

export default RoutePlanner;
