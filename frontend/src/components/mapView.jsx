
import { useEffect, useState } from "react";
import L from "leaflet";

import {
    MapContainer,
    TileLayer,
    Marker,
    Popup,
    Polyline,
    useMap,
} from "react-leaflet";

import "leaflet/dist/leaflet.css";

import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

import MapLayers from "./mapLayers.jsx";
import MapLegend from "./mapLegend.jsx";
import RoutePlanner from "./RoutePlanner.jsx";

L.Icon.Default.mergeOptions({
    iconRetinaUrl: markerIcon2x,
    iconUrl: markerIcon,
    shadowUrl: markerShadow,
});
function RouteDisplay({ routeResult }) {
    const map = useMap();

    const shortestCoordinates = routeResult?.shortest_route.coordinates.map(
        ([lon, lat]) => [lat, lon]
    ) || [];

    const riskCoordinates = routeResult?.risk_averse_route.coordinates.map(
        ([lon, lat]) => [lat, lon]
    ) || [];

    const startPosition = routeResult?.startCoordinates
        ? [routeResult.startCoordinates[1], routeResult.startCoordinates[0]]
        : null;

    const destinationPosition = routeResult?.destinationCoordinates
        ? [
            routeResult.destinationCoordinates[1],
            routeResult.destinationCoordinates[0],
        ]
        : null;

    useEffect(() => {
        if (shortestCoordinates.length > 0) {
            const bounds = [
                ...shortestCoordinates,
                ...riskCoordinates,
            ];

            map.fitBounds(bounds, { padding: [50, 50] });
        }
    }, [routeResult, map]);

    if (!routeResult) {
        return null;
    }

    return (
        <>
            {/* Shortest Route */}
            <Polyline
                positions={shortestCoordinates}
                pathOptions={{
                    color: "#2563eb",
                    weight: 6,
                    opacity: 1,
                }}
            />

            {/* Risk-Averse Route */}
            <Polyline
                positions={riskCoordinates}
                pathOptions={{
                    color: "#16a34a",
                    weight: 6,
                    opacity: 0.95,
                    dashArray: "10 8",
                }}
            />

            {/* Starting Facility */}
            {startPosition && (
                <Marker position={startPosition}>
                    <Popup>
                        <strong>START</strong>
                        <br />
                        {routeResult.start_facility.name}
                    </Popup>
                </Marker>
            )}

            {/* Destination Facility */}
            {destinationPosition && (
                <Marker position={destinationPosition}>
                    <Popup>
                        <strong>DESTINATION</strong>
                        <br />
                        {routeResult.destination_facility.name}
                    </Popup>
                </Marker>
            )}
        </>
    );
}

function MapView() {
    const [routeResult, setRouteResult] = useState(null);

    const position = [19.075, 72.885];

    return (
        <div style={{ position: "relative" }}>

            <RoutePlanner onRouteCalculated={setRouteResult} />

            <MapContainer
                center={position}
                zoom={10}
                style={{ height: "500px", width: "100%" }}
            >
                <TileLayer
                    attribution='&copy; OpenStreetMap contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                <Marker position={position}>
                    <Popup>
                        FloodLens Mumbai Monitoring Area
                    </Popup>
                </Marker>

                <MapLayers />

                <RouteDisplay routeResult={routeResult} />

            </MapContainer>

            <MapLegend />

            {/* Route Legend */}
            {routeResult && (
                <div style={{
                    position: "absolute",
                    bottom: "25px",
                    right: "10px",
                    zIndex: 1000,
                    background: "white",
                    color: "#1f2937",
                    padding: "12px 15px",
                    borderRadius: "8px",
                    boxShadow: "0 2px 10px rgba(0,0,0,0.2)",
                    fontSize: "13px",
                }}>
                    <strong>Route Legend</strong>

                    <div style={{
                        display: "flex",
                        alignItems: "center",
                        gap: "8px",
                        marginTop: "10px",
                    }}>
                        <div style={{
                            width: "30px",
                            borderTop: "4px solid #2563eb",
                        }} />
                        Shortest Route
                    </div>

                    <div style={{
                        display: "flex",
                        alignItems: "center",
                        gap: "8px",
                        marginTop: "10px",
                    }}>
                        <div style={{
                            width: "30px",
                            borderTop: "4px dashed #16a34a",
                        }} />
                        Risk-Averse Route
                    </div>

                    <div style={{ marginTop: "10px" }}>
                        <span style={{ color: "#16a34a" }}>●</span>
                        {" "}Start / Destination markers
                    </div>
                </div>
            )}

        </div>
    );
}

export default MapView;
