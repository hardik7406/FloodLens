
import { API_URL } from "./api";
import { useEffect, useState } from "react";

function RainfallSimulator() {
    const [scenarios, setScenarios] = useState([]);
    const [selected, setSelected] = useState("normal");
    const [rainfall, setRainfall] = useState(150);
    const [duration, setDuration] = useState(24);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [impactSummary, setImpactSummary] = useState(null);

    const API = API_URL;

    useEffect(() => {
        fetch(`${API}/api/rainfall/scenarios`)
            .then(response => {
                if (!response.ok) {
                    throw new Error("Unable to load scenarios");
                }
                return response.json();
            })
            .then(data => {
                setScenarios(data.scenarios);
            })
            .catch(() => {
                setError("Could not load rainfall scenarios.");
            });
        fetch(`${API}/api/impact/roads`)
            .then(response => {
                if (!response.ok) {
                    throw new Error("Unable to load road impact data");
                }
                return response.json();
            })
            .then(data => {
                const summary = {
                    Low: 0,
                    Moderate: 0,
                    High: 0,
                    "Very High": 0,
                };

                data.features.forEach(feature => {
                    const category = feature.properties?.impact_category;

                    if (category in summary) {
                        summary[category]++;
                    }
                });

                setImpactSummary(summary);
            })
            .catch(error => {
                console.error("Road impact summary:", error);
            });
    }, []);

    async function runScenario() {
        setLoading(true);
        setError("");

        try {
            let url;

            if (selected === "custom") {
                url = `${API}/api/rainfall/custom?rainfall_mm=${rainfall}&duration_hours=${duration}`;
            } else {
                url = `${API}/api/rainfall/scenario/${selected}`;
            }

            const response = await fetch(url);

            if (!response.ok) {
                throw new Error("Invalid scenario");
            }

            const data = await response.json();
            console.log("RAINFALL RESULT:", data);
            setResult(data);

        } catch (err) {
            setError(err.message);
            setResult(null);
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="rainfall-simulator">

            <h2>Rainfall Scenario Simulator</h2>

            <p>
                Explore different rainfall conditions
                across the FloodLens study area.
            </p>

            <div className="scenario-options">

                {["normal", "heavy", "extreme", "custom"].map(option => (
                    <button
                        key={option}
                        onClick={() => {
                            setSelected(option);
                            setResult(null);
                            setError("");
                        }}
                        className={selected === option ? "active" : ""}
                    >
                        {option.charAt(0).toUpperCase() + option.slice(1)}
                    </button>
                ))}

            </div>

            {selected === "custom" && (
                <div className="custom-inputs">

                    <label>
                        Rainfall (mm)

                        <input
                            type="number"
                            min="0"
                            step="1"
                            value={rainfall}
                            onChange={e => setRainfall(e.target.value)}
                        />
                    </label>

                    <label>
                        Duration (hours)

                        <input
                            type="number"
                            min="0.1"
                            step="0.5"
                            value={duration}
                            onChange={e => setDuration(e.target.value)}
                        />
                    </label>

                </div>
            )}

            <button
                onClick={runScenario}
                disabled={loading}
            >
                {loading ? "Calculating..." : "Run Scenario"}
            </button>

            {error && (
                <p className="error">{error}</p>
            )}

            {result && (
                <div className="scenario-result">

                    <h3>{result.name}</h3>

                    <p>
                        Rainfall:
                        <strong> {result.rainfall_mm} mm</strong>
                    </p>

                    <p>
                        Duration:
                        <strong> {result.duration_hours} hours</strong>
                    </p>

                    <p>
                        Average intensity:
                        <strong>
                            {" "}
                            {result.average_intensity_mm_per_hour.toFixed(2)}
                            {" "}mm/hour
                        </strong>
                    </p>

                    <small>
                        This is an illustrative rainfall scenario,
                        not a prediction of actual flooding.
                    </small>

                </div>
            )}

        </div>
    );
}

export default RainfallSimulator;
