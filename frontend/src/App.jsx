
import EmergencyExposureSummary from "./components/EmergencyExposureSummary";
import MapView from "./components/mapView";
import "./App.css";
import RainfallSimulator from "./components/RainfallSimulator";
function App() {
  return (
    <div className="dashboard">

      <aside className="sidebar">
        <h2>🌊 FloodLens</h2>
        <p className="subtitle">Flood Intelligence Platform</p>

        <nav>
          <div className="nav-item active">Dashboard</div>
          <div className="nav-item">Flood Risk Analysis</div>
          <div className="nav-item">Road Accessibility</div>
          <div className="nav-item">Emergency Facilities</div>
          <div className="nav-item">Scenario Simulator</div>
        </nav>

        <div className="sidebar-footer">
          Mumbai Pilot Project
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h1>Dashboard Overview</h1>
            <p>Hyperlocal Flood Impact and Emergency Accessibility Intelligence</p>
          </div>
          <span className="status">● System Online</span>
        </header>

        <section className="stats">
          <div className="stat-card">
            <p>Monitoring Region</p>
            <h2>Mumbai</h2>
          </div>

          <div className="stat-card">
            <p>Map Status</p>
            <h2>Active</h2>
          </div>

          <div className="stat-card">
            <p>Analysis Mode</p>
            <h2>Scenario Based</h2>
          </div>
        </section>
        <EmergencyExposureSummary />

        <section className="map-section">
          <div className="section-heading">
            <h2>Geographical Overview</h2>
            <span>Mumbai, Maharashtra</span>
          </div>

          <MapView />
          <RainfallSimulator />
        </section>

      </main>
    </div>
  );
}

export default App;
