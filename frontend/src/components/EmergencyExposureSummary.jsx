import { API_URL } from "./api";
import { useEffect, useState } from "react";

function EmergencyExposureSummary() {
    const [summary, setSummary] = useState(null);
    const [error, setError] = useState("");

    useEffect(() => {
        fetch(`${API_URL}/api/analysis/facility-exposure`)
            .then(response => {
                if (!response.ok) {
                    throw new Error("Unable to load exposure data");
                }
                return response.json();
            })
            .then(data => setSummary(data.summary))
            .catch(error => setError(error.message));
    }, []);

    const cards = [
        {
            label: "Total Facilities",
            value: summary?.total_facilities,
            color: "#2563EB",
        },
        {
            label: "Within 100m",
            value: summary?.within_100m,
            color: "#DC2626",
        },
        {
            label: "Within 250m",
            value: summary?.within_250m,
            color: "#F97316",
        },
        {
            label: "Within 500m",
            value: summary?.within_500m,
            color: "#CA8A04",
        },
    ];

    return (
        <section className="exposure-section">
            <div className="section-heading">
                <h2>Emergency Facility Exposure</h2>
                <span>Proximity to vulnerable roads</span>
            </div>

            {error && <p className="error">{error}</p>}

            <div className="exposure-grid">
                {cards.map(card => (
                    <div className="exposure-card" key={card.label}>
                        <p>{card.label}</p>
                        <h2 style={{ color: card.color }}>
                            {card.value ?? (error ? "—" : "...")}
                        </h2>
                    </div>
                ))}
            </div>
        </section>
    );
}

export default EmergencyExposureSummary;
