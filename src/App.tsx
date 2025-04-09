// src/App.tsx

import React, { useState, useMemo } from 'react';
import Layout from './components/Layout';
import { Home, Users, Database, TrendingUp } from 'lucide-react';
import DataExplorer from './components/DataExplorer';
import PersonaBuilder from './components/PersonaBuilder';
import BusinessPlanningDashboard from './components/businessplanning/BusinessPlanningDashboard';
import { africanBusinessData } from './data/BusinessData';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

export type View = 'dashboard' | 'explorer' | 'persona' | 'planning' | 'reports';

/**
 * Predefined coordinates for cities.
 * Extend this dictionary with as many cities as you require.
 */
const cityCoordinates: Record<string, { lat: number; lng: number }> = {
  "Lagos": { lat: 6.5244, lng: 3.3792 },
  "Abuja": { lat: 9.0765, lng: 7.3986 },
  "Port Harcourt": { lat: 4.8242, lng: 7.0937 },
  "Ibadan": { lat: 7.3775, lng: 3.9470 },
  "Accra": { lat: 5.6037, lng: -0.1870 },
  "Kumasi": { lat: 6.6666, lng: -1.6167 },
  "Abidjan": { lat: 5.3600, lng: -4.0083 },
  "Cape Town": { lat: -33.9249, lng: 18.4241 },
  "Bloemfontein": { lat: -29.085, lng: 26.159 },
  "Cairo": { lat: 30.0444, lng: 31.2357 },
  "Casablanca": { lat: 33.5731, lng: -7.5898 },
};

//
// MapView component: Displays markers for each unique city in your data
// (only those cities that have coordinates in the cityCoordinates lookup).
//
const MapView: React.FC = () => {
  // Extract unique cities from your dataset that have coordinates defined.
  const uniqueCities = useMemo(() => {
    const cities = new Set<string>();
    africanBusinessData.forEach(item => {
      if (cityCoordinates[item.city]) {
        cities.add(item.city);
      }
    });
    return Array.from(cities);
  }, []);

  return (
    <div>
      <h2 className="text-xl font-bold mb-4">Where we have collected our data so far</h2>
      <div className="h-96 rounded-lg overflow-hidden shadow-sm border border-gray-200">
        <MapContainer center={[10, 10]} zoom={3} style={{ height: '100%', width: '100%' }}>
          <TileLayer
            attribution="&copy; OpenStreetMap contributors"
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {uniqueCities.map((city, idx) => {
            const coord = cityCoordinates[city];
            return (
              <Marker key={idx} position={[coord.lat, coord.lng]}>
                <Popup>{city}</Popup>
              </Marker>
            );
          })}
        </MapContainer>
      </div>
    </div>
  );
};

/**
 * Dashboard view on the homepage.
 * Now includes dynamic stat cards and a map.
 */
const Dashboard: React.FC = () => {
  const totalSMEs = useMemo(() => {
    const uniqueProducts = new Set(africanBusinessData.map(item => item.product_name));
    return uniqueProducts.size;
  }, []);
  const countriesCovered = useMemo(() => {
    const uniqueCountries = new Set(africanBusinessData.map(item => item.country));
    return uniqueCountries.size;
  }, []);
  const dataPoints = africanBusinessData.length;
  const activeUsers = useMemo(() => Math.floor(dataPoints / 100), [dataPoints]);

  return (
    <>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          icon={<Users className="text-hubtel-secondary" size={24} />}
          title="Total SMEs"
          value={totalSMEs.toLocaleString()}
          change="+Dynamic"
        />
        <StatCard
          icon={<Database className="text-hubtel-accent" size={24} />}
          title="Countries Covered"
          value={countriesCovered.toLocaleString()}
          change="+Dynamic"
        />
        <StatCard
          icon={<TrendingUp className="text-green-500" size={24} />}
          title="Data Points"
          value={dataPoints.toLocaleString()}
          change="+Dynamic"
        />
        <StatCard
          icon={<Home className="text-hubtel-primary" size={24} />}
          title="Active Users"
          value={activeUsers.toLocaleString()}
          change="+Dynamic"
        />
      </div>
      <div className="grid grid-cols-1 gap-6">
        <MapView />
      </div>
    </>
  );
};

const renderView = (currentView: View) => {
  switch (currentView) {
    case 'dashboard':
      return <Dashboard />;
    case 'explorer':
      return <DataExplorer />;
    case 'persona':
      return <PersonaBuilder />;
    case 'planning':
      return <BusinessPlanningDashboard />;
    default:
      return <Dashboard />;
  }
};

function App() {
  const [currentView, setCurrentView] = useState<View>('dashboard');

  return (
    <Layout currentView={currentView} onViewChange={setCurrentView}>
      {renderView(currentView)}
    </Layout>
  );
}

interface StatCardProps {
  icon: React.ReactNode;
  title: string;
  value: string;
  change: string;
}

const StatCard: React.FC<StatCardProps> = ({ icon, title, value, change }) => {
  return (
    <div className="bg-white rounded-lg shadow-sm p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="p-2 bg-gray-50 rounded-lg">{icon}</div>
        <span className="text-green-500 text-sm font-medium">{change}</span>
      </div>
      <h3 className="text-hubtel-gray text-sm mb-1">{title}</h3>
      <p className="text-2xl font-semibold text-hubtel-dark">{value}</p>
    </div>
  );
};

export default App;
