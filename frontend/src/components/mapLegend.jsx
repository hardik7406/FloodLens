
function MapLegend() {
    return (
        <div className="map-legend">
            <h4>Map Legend</h4>

            <div className="legend-item">
                <span className="legend-line road"></span>
                <span>Major Roads</span>
            </div>

            <div className="legend-item">
                <span className="legend-line water"></span>
                <span>Waterways</span>
            </div>

            <div className="legend-item">
                <span className="legend-dot"></span>
                <span>Emergency Facilities</span>
            </div>
        </div>
    );
}

export default MapLegend;
