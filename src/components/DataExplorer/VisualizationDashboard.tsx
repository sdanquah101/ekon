// src/components/VisualizationDashboard.tsx

import React, { useMemo } from 'react';
import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Popup,
  Tooltip as LeafletTooltip
} from 'react-leaflet';

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  RadialLinearScale,
  Title,
  Tooltip as ChartTooltip,
  Legend,
  Filler
} from 'chart.js';

import {
  Bar,
  Doughnut,
  Radar,
  Scatter
} from 'react-chartjs-2';

import 'leaflet/dist/leaflet.css';

// Icon imports
import { Download, Filter, Info, RefreshCw } from 'lucide-react';

/* ------------------------------------------------------------------
   1) CHART.JS REGISTRATION
   ------------------------------------------------------------------ */
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  RadialLinearScale,
  Title,
  ChartTooltip,
  Legend,
  Filler
);

/* ------------------------------------------------------------------
   2) PROPS & TYPES
   ------------------------------------------------------------------ */
interface VisualizationDashboardProps {
  mode: 'product' | 'category' | null;
  selectedProducts: string[];
  selectedCategories: string[];
  data: any[]; // adapt type as needed
}

/* ------------------------------------------------------------------
   3) HUBTEL-LIKE COLOR PALETTE
   ------------------------------------------------------------------ */
const HUBTEL_COLORS = {
  darkBlue: '#0a3055',
  orange: '#f7941d',
  teal: '#00b3a7',
  red: '#ef4444',
  green: '#10b981',
  purple: '#8b5cf6',
  yellow: '#f59e0b',
  grayDark: '#1e293b',
  grayLight: '#f8fafc',
  white: '#ffffff',
};

// For multi-segment charts:
const CHART_COLORS = [
  'rgba(10, 48, 85, 0.7)',    // darkBlue
  'rgba(247, 148, 29, 0.7)',  // orange
  'rgba(0, 179, 167, 0.7)',   // teal
  'rgba(139, 92, 246, 0.7)',  // purple
  'rgba(239, 68, 68, 0.7)',   // red
  'rgba(16, 185, 129, 0.7)',  // green
  'rgba(245, 158, 11, 0.7)',  // yellow
];

/* ------------------------------------------------------------------
   4) GROUP DATA HELPER
   ------------------------------------------------------------------ */
function groupDataByProduct(rawData: any[]) {
  const grouped: Record<string, {
    product_name: string;
    min_revenue_usd: number;
    max_revenue_usd: number;
    min_profit_margin_percent: number;
    max_profit_margin_percent: number;
    min_employees: number;
    max_employees: number;
    min_customer_base: number;
    max_customer_base: number;
    revenueValues: number[];
    profitValues: number[];
    employeeValues: number[];
    customerValues: number[];
    geoValues: number[];
  }> = {};

  rawData.forEach(item => {
    const pName = item.product_name;
    if (!grouped[pName]) {
      grouped[pName] = {
        product_name: pName,
        min_revenue_usd: item.min_revenue_usd,
        max_revenue_usd: item.max_revenue_usd,
        min_profit_margin_percent: item.min_profit_margin_percent,
        max_profit_margin_percent: item.max_profit_margin_percent,
        min_employees: item.min_employees,
        max_employees: item.max_employees,
        min_customer_base: item.min_customer_base,
        max_customer_base: item.max_customer_base,
        revenueValues: [item.avg_revenue_usd],
        profitValues: [item.avg_profit_margin_percent],
        employeeValues: [item.avg_employees],
        customerValues: [item.avg_customer_base],
        geoValues: [item.geographical_concentration_percent],
      };
    } else {
      // update min/max
      grouped[pName].min_revenue_usd = Math.min(grouped[pName].min_revenue_usd, item.min_revenue_usd);
      grouped[pName].max_revenue_usd = Math.max(grouped[pName].max_revenue_usd, item.max_revenue_usd);

      grouped[pName].min_profit_margin_percent = Math.min(grouped[pName].min_profit_margin_percent, item.min_profit_margin_percent);
      grouped[pName].max_profit_margin_percent = Math.max(grouped[pName].max_profit_margin_percent, item.max_profit_margin_percent);

      grouped[pName].min_employees = Math.min(grouped[pName].min_employees, item.min_employees);
      grouped[pName].max_employees = Math.max(grouped[pName].max_employees, item.max_employees);

      grouped[pName].min_customer_base = Math.min(grouped[pName].min_customer_base, item.min_customer_base);
      grouped[pName].max_customer_base = Math.max(grouped[pName].max_customer_base, item.max_customer_base);

      grouped[pName].revenueValues.push(item.avg_revenue_usd);
      grouped[pName].profitValues.push(item.avg_profit_margin_percent);
      grouped[pName].employeeValues.push(item.avg_employees);
      grouped[pName].customerValues.push(item.avg_customer_base);
      grouped[pName].geoValues.push(item.geographical_concentration_percent);
    }
  });

  const avg = (arr: number[]) => arr.reduce((s, v) => s + v, 0) / arr.length;

  return Object.values(grouped).map(group => ({
    product_name: group.product_name,
    min_revenue_usd: group.min_revenue_usd,
    max_revenue_usd: group.max_revenue_usd,
    avg_revenue_usd: avg(group.revenueValues),

    min_profit_margin_percent: group.min_profit_margin_percent,
    max_profit_margin_percent: group.max_profit_margin_percent,
    avg_profit_margin_percent: avg(group.profitValues),

    min_employees: group.min_employees,
    max_employees: group.max_employees,
    avg_employees: avg(group.employeeValues),

    min_customer_base: group.min_customer_base,
    max_customer_base: group.max_customer_base,
    avg_customer_base: avg(group.customerValues),

    geographical_concentration_percent: avg(group.geoValues),
  }));
}

/* ------------------------------------------------------------------
   5) CSV DOWNLOAD HELPER
   ------------------------------------------------------------------ */
function downloadCSV(data: any[]) {
  if (!data || !data.length) return;
  const headers = Object.keys(data[0]);
  const csvRows = [headers.join(',')];

  data.forEach(row => {
    const values = headers.map(h => {
      const val = row[h];
      if (val === null || val === undefined) return '';
      const str = String(val);
      return str.includes(',') ? `"${str}"` : str;
    });
    csvRows.push(values.join(','));
  });

  const csvString = csvRows.join('\n');
  const blob = new Blob([csvString], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);

  const link = document.createElement('a');
  link.setAttribute('href', url);
  link.setAttribute('download', 'african_business_data.csv');
  link.style.visibility = 'hidden';

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

/* ------------------------------------------------------------------
   6) AGGREGATED METRICS
   ------------------------------------------------------------------ */
function computeAggregatedMetrics(data: any[]) {
  if (!data || !data.length) {
    return {
      avgRevenue: 0,
      minRevenue: 0,
      maxRevenue: 0,
      avgProfitMargin: 0,
      minProfitMargin: 0,
      maxProfitMargin: 0,
      avgEmployees: 0,
      minEmployees: 0,
      maxEmployees: 0,
      avgCustomerBase: 0,
      minCustomerBase: 0,
      maxCustomerBase: 0
    };
  }

  const revenues = data.map(d => d.avg_revenue_usd);
  const profitMargins = data.map(d => d.avg_profit_margin_percent);
  const employees = data.map(d => d.avg_employees);
  const customers = data.map(d => d.avg_customer_base);

  const avg = (arr: number[]) => arr.reduce((s, val) => s + val, 0) / arr.length;

  return {
    avgRevenue: avg(revenues),
    minRevenue: Math.min(...revenues),
    maxRevenue: Math.max(...revenues),
    avgProfitMargin: avg(profitMargins),
    minProfitMargin: Math.min(...profitMargins),
    maxProfitMargin: Math.max(...profitMargins),
    avgEmployees: avg(employees),
    minEmployees: Math.min(...employees),
    maxEmployees: Math.max(...employees),
    avgCustomerBase: avg(customers),
    minCustomerBase: Math.min(...customers),
    maxCustomerBase: Math.max(...customers),
  };
}

/* ------------------------------------------------------------------
   7) DASHBOARD HEADER
   ------------------------------------------------------------------ */
const DashboardHeader: React.FC<{
  title: string,
  onExport: () => void,
  onRefresh: () => void
}> = ({ title, onExport, onRefresh }) => {
  return (
    <div className="mb-8 bg-gradient-to-r from-blue-100 to-white rounded-xl shadow-lg p-6 transition-all duration-500 hover:shadow-2xl">
      <div className="flex flex-col md:flex-row justify-between items-center">
        <div className="flex items-center mb-4 md:mb-0">
          <h1 className="text-3xl font-extrabold" style={{ color: HUBTEL_COLORS.darkBlue }}>
            {title}
          </h1>
          <span className="ml-3 bg-blue-200 text-blue-900 text-xs font-semibold px-3 py-1 rounded-full animate-pulse">
            Beta
          </span>
        </div>
        <div className="flex space-x-3">
          <button
            onClick={onRefresh}
            className="flex items-center space-x-2 px-4 py-2 bg-slate-100 text-slate-700 rounded-lg hover:bg-slate-200 transition-all duration-500"
          >
            <RefreshCw size={18} className="transition-transform duration-500 hover:rotate-180" />
            <span className="font-medium">Refresh</span>
          </button>
          <button
            onClick={onExport}
            className="flex items-center space-x-2 px-4 py-2"
            style={{
              background: HUBTEL_COLORS.darkBlue,
              color: HUBTEL_COLORS.white
            }}
          >
            <Download size={18} />
            <span className="font-medium">Export Data</span>
          </button>
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   8) METRIC CARD & METRIC GRID
   ------------------------------------------------------------------ */
const MetricCard: React.FC<{
  title: string,
  value: string | number,
  subValue?: string,
  icon?: React.ReactNode,
  color?: string
}> = ({ title, value, subValue, icon, color = HUBTEL_COLORS.darkBlue }) => {
  return (
    <div
      className="bg-white/80 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 transition-transform duration-500 hover:scale-105 hover:shadow-2xl"
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-slate-600">{title}</p>
          <p className="text-3xl font-bold mt-2" style={{ color }}>{value}</p>
          {subValue && <p className="text-xs text-slate-500 mt-1">{subValue}</p>}
        </div>
        {icon}
      </div>
    </div>
  );
};

const KeyMetricsGrid: React.FC<{ metrics: any }> = ({ metrics }) => {
  if (!metrics) return null;

  const formatCurrency = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0
  });

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8 transition-all duration-500">
      <MetricCard
        title="Average Revenue"
        value={formatCurrency.format(metrics.avgRevenue)}
        subValue={`Range: ${formatCurrency.format(metrics.minRevenue)} - ${formatCurrency.format(metrics.maxRevenue)}`}
        color={HUBTEL_COLORS.darkBlue}
      />
      <MetricCard
        title="Average Profit Margin"
        value={`${metrics.avgProfitMargin.toFixed(1)}%`}
        subValue={`Range: ${metrics.minProfitMargin}% - ${metrics.maxProfitMargin}%`}
        color={HUBTEL_COLORS.green}
      />
      <MetricCard
        title="Average Team Size"
        value={metrics.avgEmployees.toFixed(1)}
        subValue={`Range: ${metrics.minEmployees} - ${metrics.maxEmployees} employees`}
        color={HUBTEL_COLORS.teal}
      />
      <MetricCard
        title="Average Customer Base"
        value={metrics.avgCustomerBase.toFixed(0)}
        subValue={`Range: ${metrics.minCustomerBase} - ${metrics.maxCustomerBase} customers`}
        color={HUBTEL_COLORS.orange}
      />
    </div>
  );
};

/* ------------------------------------------------------------------
   9) MAP: GEOGRAPHICAL CONCENTRATION
   ------------------------------------------------------------------ */
const GeoConcentrationMap: React.FC<{ data: any[] }> = ({ data }) => {
  // Replace with your own known city coordinates
  const cityCoordinates: { [key: string]: [number, number] } = {
    'Port Elizabeth': [-33.9608, 25.6022],
    'Abidjan': [5.359, -4.008],
    'Bloemfontein': [-29.085, 26.159],
    // ...
  };

  const dataPoints = data.filter(item => cityCoordinates[item.city]);
  // Rough center of Africa:
  const center: [number, number] = [4, 12];

  const getColorByConcentration = (concentration: number) => {
    if (concentration > 15) return '#d73027';
    if (concentration > 10) return '#fc8d59';
    if (concentration > 5) return '#fee08b';
    return '#4575b4';
  };

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8 transition-all duration-500 hover:shadow-2xl">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Geographical Business Concentration
      </h2>
      <div className="h-96 rounded overflow-hidden border border-slate-200">
        <MapContainer
          center={center}
          zoom={3}
          style={{ height: '100%', width: '100%' }}
          scrollWheelZoom={false}
        >
          <TileLayer
            attribution='&copy; OpenStreetMap'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {dataPoints.map((item, index) => (
            <CircleMarker
              key={index}
              center={cityCoordinates[item.city]}
              radius={Math.max(5, item.geographical_concentration_percent * 0.8)}
              fillColor={getColorByConcentration(item.geographical_concentration_percent)}
              color="#000"
              weight={1}
              opacity={0.8}
              fillOpacity={0.6}
            >
              <LeafletTooltip direction="top" offset={[0, -5]} opacity={1}>
                <div className="font-medium">{item.product_name}</div>
                <div>{item.city}, {item.country}</div>
                <div>Concentration: {item.geographical_concentration_percent}%</div>
              </LeafletTooltip>
              <Popup>
                <div className="text-sm">
                  <h3 className="font-bold text-base">{item.product_name}</h3>
                  <p className="text-slate-600">{item.category}</p>
                  <p className="text-slate-700">{item.city}, {item.country}</p>
                  <div className="mt-2">
                    <div>
                      <span className="font-medium">Concentration:</span> {item.geographical_concentration_percent}%
                    </div>
                    <div>
                      <span className="font-medium">Avg Revenue:</span> ${item.avg_revenue_usd.toLocaleString()}
                    </div>
                    <div>
                      <span className="font-medium">Profit Margin:</span> {item.avg_profit_margin_percent}%
                    </div>
                  </div>
                </div>
              </Popup>
            </CircleMarker>
          ))}
        </MapContainer>
      </div>
      <div className="flex justify-center mt-4 text-xs">
        <div className="flex items-center gap-2">
          <span>Concentration Level:</span>
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 inline-block bg-[#4575b4]" />
            <span>Low (&lt;5%)</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 inline-block bg-[#fee08b]" />
            <span>Medium (5-10%)</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 inline-block bg-[#fc8d59]" />
            <span>Medium-high (10-15%)</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="w-3 h-3 inline-block bg-[#d73027]" />
            <span>High (&gt;15%)</span>
          </div>
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   10) SCATTER CHART: REVENUE VS. PROFIT
   ------------------------------------------------------------------ */
const RevenueVsProfitabilityChart: React.FC<{ data: any[] }> = ({ data }) => {
  const scatterData = {
    datasets: [
      {
        label: 'Products',
        data: data.map(item => ({
          x: item.avg_revenue_usd,
          y: item.avg_profit_margin_percent,
          product: item.product_name,
          category: item.category,
          country: item.country
        })),
        backgroundColor: data.map((_, i) => CHART_COLORS[i % CHART_COLORS.length]),
        borderColor: 'rgba(0, 0, 0, 0.1)',
        borderWidth: 1,
        pointRadius: 7,
        pointHoverRadius: 10,
      }
    ]
  };

  const options = {
    scales: {
      x: {
        title: { display: true, text: 'Average Revenue (USD)', font: { weight: 'bold' } },
        ticks: {
          callback: (val: number) => `$${val.toLocaleString()}`
        }
      },
      y: {
        title: { display: true, text: 'Profit Margin (%)', font: { weight: 'bold' } },
        ticks: {
          callback: (val: number) => `${val}%`
        }
      }
    },
    plugins: {
      tooltip: {
        callbacks: {
          label: (ctx: any) => {
            const point = ctx.raw;
            return [
              `Product: ${point.product}`,
              `Category: ${point.category}`,
              `Country: ${point.country}`,
              `Revenue: $${point.x.toLocaleString()}`,
              `Profit Margin: ${point.y}%`
            ];
          }
        }
      }
    },
    maintainAspectRatio: false
  };

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8 transition-all duration-500 hover:shadow-2xl">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Revenue vs. Profitability
      </h2>
      <div className="h-80">
        <Scatter data={scatterData} options={options} />
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   11) RADAR (SPIDER) CHART
   ------------------------------------------------------------------ */
const ProductPerformanceRadar: React.FC<{ data: any[] }> = ({ data }) => {
  // Group data by product, then pick top 5 by revenue
  const grouped = groupDataByProduct(data);
  const sorted = grouped.sort((a, b) => b.avg_revenue_usd - a.avg_revenue_usd);
  const topFive = sorted.slice(0, 5);

  const radarData = {
    labels: ['Revenue', 'Profit Margin', 'Employees', 'Customer Base', 'Geographic Reach'],
    datasets: topFive.map((item, index) => {
      const normalizedRevenue = (item.avg_revenue_usd / 200000) * 100;
      const normalizedProfit = (item.avg_profit_margin_percent / 50) * 100;
      const normalizedEmployees = (item.avg_employees / 30) * 100;
      const normalizedCustomers = (item.avg_customer_base / 6000) * 100;
      const normalizedGeo = (item.geographical_concentration_percent / 20) * 100;

      return {
        label: item.product_name,
        data: [
          normalizedRevenue,
          normalizedProfit,
          normalizedEmployees,
          normalizedCustomers,
          normalizedGeo
        ],
        backgroundColor: CHART_COLORS[index % CHART_COLORS.length].replace('0.7', '0.2'),
        borderColor: CHART_COLORS[index % CHART_COLORS.length],
        borderWidth: 2,
      };
    })
  };

  const options = {
    scales: {
      r: {
        angleLines: { display: true },
        suggestedMin: 0,
        suggestedMax: 100,
        ticks: {
          backdropColor: 'transparent',
          stepSize: 20
        }
      }
    },
    plugins: {
      legend: { position: 'bottom' as const }
    },
    maintainAspectRatio: false
  };

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8 transition-all duration-500 hover:shadow-2xl">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Product Performance Metrics
      </h2>
      <div className="h-80">
        <Radar data={radarData} options={options} />
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   12) CATEGORY DISTRIBUTION (DOUGHNUT)
   ------------------------------------------------------------------ */
const CategoryDistribution: React.FC<{ data: any[] }> = ({ data }) => {
  const categoryCounts = data.reduce((acc: Record<string, number>, row) => {
    acc[row.category] = (acc[row.category] || 0) + 1;
    return acc;
  }, {});

  const pieData = {
    labels: Object.keys(categoryCounts),
    datasets: [
      {
        data: Object.values(categoryCounts),
        backgroundColor: CHART_COLORS,
        borderColor: HUBTEL_COLORS.white,
        borderWidth: 2
      }
    ]
  };

  const options = {
    plugins: {
      legend: {
        position: 'right' as const,
        labels: {
          padding: 15,
          usePointStyle: true,
          pointStyle: 'circle'
        }
      }
    },
    maintainAspectRatio: false,
    cutout: '60%',
  };

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8 transition-all duration-500 hover:shadow-2xl">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Product Categories Distribution
      </h2>
      <div className="h-72">
        <Doughnut data={pieData} options={options} />
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   13) BAR CHART: REVENUE COMPARISON
   ------------------------------------------------------------------ */
const RevenueComparisonChart: React.FC<{ data: any[] }> = ({ data }) => {
  const grouped = groupDataByProduct(data);
  const sortedData = grouped.sort((a, b) => b.avg_revenue_usd - a.avg_revenue_usd);
  const topProducts = sortedData.slice(0, 7);

  const chartData = {
    labels: topProducts.map(item => item.product_name),
    datasets: [
      {
        label: 'Minimum Revenue',
        data: topProducts.map(item => item.min_revenue_usd),
        backgroundColor: 'rgba(10, 48, 85, 0.6)', // darkBlueish
        borderColor: 'rgba(10, 48, 85, 1)',
        borderWidth: 1,
      },
      {
        label: 'Average Revenue',
        data: topProducts.map(item => item.avg_revenue_usd),
        backgroundColor: 'rgba(247, 148, 29, 0.6)', // orange
        borderColor: 'rgba(247, 148, 29, 1)',
        borderWidth: 1,
      },
      {
        label: 'Maximum Revenue',
        data: topProducts.map(item => item.max_revenue_usd),
        backgroundColor: 'rgba(0, 179, 167, 0.6)', // teal
        borderColor: 'rgba(0, 179, 167, 1)',
        borderWidth: 1,
      }
    ]
  };

  const options = {
    scales: {
      x: { grid: { display: false } },
      y: {
        title: { display: true, text: 'Revenue (USD)', font: { weight: 'bold' } },
        ticks: {
          callback: (val: number) => `$${val.toLocaleString()}`
        }
      }
    },
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'top' as const }
    }
  };

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8 transition-all duration-500 hover:shadow-2xl">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Revenue Comparison (Top Products)
      </h2>
      <div className="h-80">
        <Bar data={chartData} options={options} />
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   14) TABLE: BUSINESS INSIGHTS
   ------------------------------------------------------------------ */
const BusinessInsightsTable: React.FC<{ data: any[] }> = ({ data }) => {
  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8 overflow-hidden transition-all duration-500 hover:shadow-2xl">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-semibold" style={{ color: HUBTEL_COLORS.darkBlue }}>
          Business Insights
        </h2>
        <div className="flex items-center">
          <Filter size={18} className="text-slate-500 mr-2" />
          <span className="text-sm text-slate-500">Filter</span>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full border-collapse">
          <thead>
            <tr className="bg-slate-50">
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-600 border-b">Product</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-600 border-b">Category</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-600 border-b">Location</th>
              <th className="px-4 py-3 text-right text-sm font-semibold text-slate-600 border-b">Avg Revenue</th>
              <th className="px-4 py-3 text-right text-sm font-semibold text-slate-600 border-b">Profit Margin</th>
              <th className="px-4 py-3 text-right text-sm font-semibold text-slate-600 border-b">Initial Capital</th>
              <th className="px-4 py-3 text-right text-sm font-semibold text-slate-600 border-b">Team Size</th>
            </tr>
          </thead>
          <tbody>
            {data.map((item, index) => (
              <tr
                key={index}
                className={`${index % 2 === 0 ? 'bg-white' : 'bg-slate-50'} hover:bg-slate-100 transition-colors`}
              >
                <td className="px-4 py-3 text-sm text-slate-800 border-b">{item.product_name}</td>
                <td className="px-4 py-3 text-sm text-slate-600 border-b">{item.category}</td>
                <td className="px-4 py-3 text-sm text-slate-600 border-b">{item.city}, {item.country}</td>
                <td className="px-4 py-3 text-sm text-right text-slate-800 border-b">
                  ${item.avg_revenue_usd.toLocaleString()}
                </td>
                <td className="px-4 py-3 text-sm text-right border-b">
                  <span
                    className={`px-2 py-1 rounded-full text-xs transition-colors ${item.avg_profit_margin_percent > 30 ? 'bg-green-100 text-green-800'
                      : item.avg_profit_margin_percent > 15 ? 'bg-blue-100 text-blue-800'
                        : 'bg-orange-100 text-orange-800'
                      }`}
                  >
                    {item.avg_profit_margin_percent}%
                  </span>
                </td>
                <td className="px-4 py-3 text-sm text-right text-slate-600 border-b">
                  ${item.min_entry_capital_usd.toLocaleString()}
                </td>
                <td className="px-4 py-3 text-sm text-right text-slate-600 border-b">
                  {item.avg_employees}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   15) CROSS TAB: COUNTRY VS. CATEGORY
   ------------------------------------------------------------------ */
const EnhancedCrossTabulation: React.FC<{ data: any[] }> = ({ data }) => {
  const countries = Array.from(new Set(data.map(item => item.country)));
  const categories = Array.from(new Set(data.map(item => item.category)));

  const tableData = countries.map(country => {
    const row: Record<string, number | string> = { country };
    categories.forEach(cat => {
      const matching = data.filter(x => x.country === country && x.category === cat);
      const count = matching.length;
      if (count > 0) {
        const avgRevenue = matching.reduce((sum, row) => sum + row.avg_revenue_usd, 0) / count;
        row[`${cat}_count`] = count;
        row[`${cat}_revenue`] = avgRevenue;
      } else {
        row[`${cat}_count`] = 0;
        row[`${cat}_revenue`] = 0;
      }
    });
    return row;
  });

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8 overflow-hidden transition-all duration-500 hover:shadow-2xl">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-semibold" style={{ color: HUBTEL_COLORS.darkBlue }}>
          Products by Country and Category
        </h2>
        <div className="flex items-center text-blue-600">
          <Info size={18} className="mr-2" />
          <span className="text-sm">Showing count (avg. revenue)</span>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full border-collapse">
          <thead>
            <tr className="bg-slate-50">
              <th className="px-3 py-2 text-left text-sm font-semibold text-slate-600 border-b">
                Country
              </th>
              {categories.map((cat, idx) => (
                <th
                  key={idx}
                  className="px-3 py-2 text-center text-sm font-semibold text-slate-600 border-b"
                >
                  {cat}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {tableData.map((row, i) => (
              <tr
                key={i}
                className={`${i % 2 === 0 ? 'bg-white' : 'bg-slate-50'} hover:bg-slate-100 transition-colors`}
              >
                <td className="px-3 py-3 text-sm font-semibold text-slate-800 border-b">
                  {row.country}
                </td>
                {categories.map((cat, j) => {
                  const count = row[`${cat}_count`] as number;
                  const revenue = row[`${cat}_revenue`] as number;
                  return (
                    <td
                      key={j}
                      className="px-3 py-3 text-center text-sm border-b"
                    >
                      {count > 0 ? (
                        <>
                          <span className="font-semibold text-slate-800">
                            {count}
                          </span>
                          <span className="block text-xs text-slate-500">
                            (${revenue.toLocaleString(undefined, { maximumFractionDigits: 0 })})
                          </span>
                        </>
                      ) : (
                        <span className="text-slate-400">—</span>
                      )}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   ============= NEW CHART #1: Profit Margin Range ================
   Grouped bars for min/avg/max profit margin per product or category
------------------------------------------------------------------ */
const ProfitMarginRangeChart: React.FC<{ data: any[], mode: 'product' | 'category' | null }> = ({ data, mode }) => {
  // We'll group by product_name or by category
  const grouped = useMemo(() => {
    if (!data.length) return [];
    if (mode === 'product') {
      // group by product name
      return data.map(item => ({
        label: item.product_name,
        minMargin: item.min_profit_margin_percent,
        avgMargin: item.avg_profit_margin_percent,
        maxMargin: item.max_profit_margin_percent
      }));
    } else {
      // group by category
      // we might have multiple rows with the same category, so let's average them
      const catMap: Record<string, { cat: string; minArr: number[]; avgArr: number[]; maxArr: number[] }> = {};
      data.forEach(item => {
        const c = item.category;
        if (!catMap[c]) {
          catMap[c] = { cat: c, minArr: [item.min_profit_margin_percent], avgArr: [item.avg_profit_margin_percent], maxArr: [item.max_profit_margin_percent] };
        } else {
          catMap[c].minArr.push(item.min_profit_margin_percent);
          catMap[c].avgArr.push(item.avg_profit_margin_percent);
          catMap[c].maxArr.push(item.max_profit_margin_percent);
        }
      });
      const average = (arr: number[]) => arr.reduce((sum, val) => sum + val, 0) / arr.length;
      return Object.values(catMap).map(grp => ({
        label: grp.cat,
        minMargin: average(grp.minArr),
        avgMargin: average(grp.avgArr),
        maxMargin: average(grp.maxArr),
      }));
    }
  }, [data, mode]);

  const chartData = {
    labels: grouped.map(g => g.label),
    datasets: [
      {
        label: 'Min Margin',
        data: grouped.map(g => g.minMargin),
        backgroundColor: 'rgba(239, 68, 68, 0.6)', // red
        borderColor: 'rgba(239, 68, 68, 1)',
        borderWidth: 1,
      },
      {
        label: 'Avg Margin',
        data: grouped.map(g => g.avgMargin),
        backgroundColor: 'rgba(16, 185, 129, 0.6)', // green
        borderColor: 'rgba(16, 185, 129, 1)',
        borderWidth: 1,
      },
      {
        label: 'Max Margin',
        data: grouped.map(g => g.maxMargin),
        backgroundColor: 'rgba(139, 92, 246, 0.6)', // purple
        borderColor: 'rgba(139, 92, 246, 1)',
        borderWidth: 1,
      }
    ]
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        title: { display: true, text: 'Profit Margin (%)', font: { weight: 'bold' } },
        ticks: {
          callback: (val: number) => `${val}%`
        }
      }
    },
    plugins: {
      legend: { position: 'top' as const },
      tooltip: {
        callbacks: {
          label: (ctx: any) => `${ctx.parsed.y.toFixed(1)}%`
        }
      }
    }
  };

  if (!grouped.length) return null;

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Profit Margin Range
      </h2>
      <div className="h-80">
        <Bar data={chartData} options={options} />
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   ============= NEW CHART #2: Employee Range ================
   Grouped bars for min/avg/max employees per product or category
------------------------------------------------------------------ */
const EmployeeRangeChart: React.FC<{ data: any[], mode: 'product' | 'category' | null }> = ({ data, mode }) => {
  const grouped = useMemo(() => {
    if (!data.length) return [];
    if (mode === 'product') {
      return data.map(item => ({
        label: item.product_name,
        minEmp: item.min_employees,
        avgEmp: item.avg_employees,
        maxEmp: item.max_employees
      }));
    } else {
      // group by category
      const catMap: Record<string, { cat: string; minArr: number[]; avgArr: number[]; maxArr: number[] }> = {};
      data.forEach(item => {
        const c = item.category;
        if (!catMap[c]) {
          catMap[c] = { cat: c, minArr: [item.min_employees], avgArr: [item.avg_employees], maxArr: [item.max_employees] };
        } else {
          catMap[c].minArr.push(item.min_employees);
          catMap[c].avgArr.push(item.avg_employees);
          catMap[c].maxArr.push(item.max_employees);
        }
      });
      const average = (arr: number[]) => arr.reduce((sum, val) => sum + val, 0) / arr.length;
      return Object.values(catMap).map(grp => ({
        label: grp.cat,
        minEmp: average(grp.minArr),
        avgEmp: average(grp.avgArr),
        maxEmp: average(grp.maxArr),
      }));
    }
  }, [data, mode]);

  const chartData = {
    labels: grouped.map(g => g.label),
    datasets: [
      {
        label: 'Min Employees',
        data: grouped.map(g => g.minEmp),
        backgroundColor: 'rgba(10, 48, 85, 0.6)', // darkBlue
        borderColor: 'rgba(10, 48, 85, 1)',
        borderWidth: 1,
      },
      {
        label: 'Avg Employees',
        data: grouped.map(g => g.avgEmp),
        backgroundColor: 'rgba(247, 148, 29, 0.6)', // orange
        borderColor: 'rgba(247, 148, 29, 1)',
        borderWidth: 1,
      },
      {
        label: 'Max Employees',
        data: grouped.map(g => g.maxEmp),
        backgroundColor: 'rgba(0, 179, 167, 0.6)', // teal
        borderColor: 'rgba(0, 179, 167, 1)',
        borderWidth: 1,
      }
    ]
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        title: { display: true, text: 'Employees', font: { weight: 'bold' } }
      }
    },
    plugins: {
      legend: { position: 'top' as const }
    }
  };

  if (!grouped.length) return null;

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Employee Range
      </h2>
      <div className="h-80">
        <Bar data={chartData} options={options} />
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------
   ============= NEW CHART #3: Customer Base Range ================
   Grouped bars for min/avg/max customer base per product or category
------------------------------------------------------------------ */
const CustomerBaseRangeChart: React.FC<{ data: any[], mode: 'product' | 'category' | null }> = ({ data, mode }) => {
  const grouped = useMemo(() => {
    if (!data.length) return [];
    if (mode === 'product') {
      return data.map(item => ({
        label: item.product_name,
        minC: item.min_customer_base,
        avgC: item.avg_customer_base,
        maxC: item.max_customer_base
      }));
    } else {
      // group by category
      const catMap: Record<string, { cat: string; minArr: number[]; avgArr: number[]; maxArr: number[] }> = {};
      data.forEach(item => {
        const c = item.category;
        if (!catMap[c]) {
          catMap[c] = { cat: c, minArr: [item.min_customer_base], avgArr: [item.avg_customer_base], maxArr: [item.max_customer_base] };
        } else {
          catMap[c].minArr.push(item.min_customer_base);
          catMap[c].avgArr.push(item.avg_customer_base);
          catMap[c].maxArr.push(item.max_customer_base);
        }
      });
      const average = (arr: number[]) => arr.reduce((sum, val) => sum + val, 0) / arr.length;
      return Object.values(catMap).map(grp => ({
        label: grp.cat,
        minC: average(grp.minArr),
        avgC: average(grp.avgArr),
        maxC: average(grp.maxArr),
      }));
    }
  }, [data, mode]);

  const chartData = {
    labels: grouped.map(g => g.label),
    datasets: [
      {
        label: 'Min Customer Base',
        data: grouped.map(g => g.minC),
        backgroundColor: 'rgba(239, 68, 68, 0.6)', // red
        borderColor: 'rgba(239, 68, 68, 1)',
        borderWidth: 1,
      },
      {
        label: 'Avg Customer Base',
        data: grouped.map(g => g.avgC),
        backgroundColor: 'rgba(139, 92, 246, 0.6)', // purple
        borderColor: 'rgba(139, 92, 246, 1)',
        borderWidth: 1,
      },
      {
        label: 'Max Customer Base',
        data: grouped.map(g => g.maxC),
        backgroundColor: 'rgba(245, 158, 11, 0.6)', // yellowish
        borderColor: 'rgba(245, 158, 11, 1)',
        borderWidth: 1,
      }
    ]
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        title: { display: true, text: 'Customer Base', font: { weight: 'bold' } }
      }
    },
    plugins: {
      legend: { position: 'top' as const }
    }
  };

  if (!grouped.length) return null;

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Customer Base Range
      </h2>
      <div className="h-80">
        <Bar data={chartData} options={options} />
      </div>
    </div>
  );
};


/* ------------------------------------------------------------------
   ============= NEW CHART #5: Profit Margin by Country ================
   Bar chart showing average profit margin per country
------------------------------------------------------------------ */
const ProfitMarginByCountryChart: React.FC<{ data: any[] }> = ({ data }) => {
  // We'll average profit margins by country
  const countryMap: Record<string, number[]> = {};
  data.forEach(item => {
    if (!countryMap[item.country]) {
      countryMap[item.country] = [item.avg_profit_margin_percent];
    } else {
      countryMap[item.country].push(item.avg_profit_margin_percent);
    }
  });

  const labels = Object.keys(countryMap);
  const avg = (arr: number[]) => arr.reduce((s, v) => s + v, 0) / arr.length;

  const chartData = {
    labels,
    datasets: [
      {
        label: 'Average Profit Margin (%)',
        data: labels.map(c => avg(countryMap[c])),
        backgroundColor: 'rgba(59, 130, 246, 0.6)', // a blueish
        borderColor: 'rgba(59, 130, 246, 1)',
        borderWidth: 1
      }
    ]
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      y: {
        title: { display: true, text: 'Profit Margin (%)', font: { weight: 'bold' } },
        ticks: {
          callback: (val: number) => `${val}%`
        }
      }
    },
    plugins: {
      legend: { position: 'top' as const }
    }
  };

  if (!labels.length) return null;

  return (
    <div className="bg-white/90 backdrop-filter backdrop-blur-sm rounded-xl shadow-lg p-6 mb-8">
      <h2 className="text-xl font-semibold mb-4" style={{ color: HUBTEL_COLORS.darkBlue }}>
        Profit Margin by Country
      </h2>
      <div className="h-80">
        <Bar data={chartData} options={options} />
      </div>
    </div>
  );
};


/* ------------------------------------------------------------------
   16) MAIN DASHBOARD COMPONENT
   ------------------------------------------------------------------ */
const VisualizationDashboard: React.FC<VisualizationDashboardProps> = ({
  mode,
  selectedProducts,
  selectedCategories,
  data,
}) => {
  // 1) Filter data based on selection mode
  let filteredData = [];
  if (mode === 'product') {
    filteredData = data.filter(d => selectedProducts.includes(d.product_name));
  } else if (mode === 'category') {
    filteredData = data.filter(d => selectedCategories.includes(d.category));
  } else {
    // If no mode, or no selections, you can show everything or empty
    filteredData = data;
  }

  // 2) Compute aggregated metrics
  const metrics = useMemo(() => computeAggregatedMetrics(filteredData), [filteredData]);

  return (
    <div className="p-8 bg-gradient-to-br from-indigo-50 to-white min-h-screen animate-fadeIn">
      {/* Header with Export & Refresh */}
      <DashboardHeader
        title="Analysis Dashboard"
        onExport={() => downloadCSV(filteredData)}
        onRefresh={() => window.location.reload()}
      />

      {/* Key Metrics */}
      <KeyMetricsGrid metrics={metrics} />

      {/* 1) Existing Map */}
      <GeoConcentrationMap data={filteredData} />

      {/* 2) Existing Scatter: Revenue vs Profit */}
      <RevenueVsProfitabilityChart data={filteredData} />

      {/* 3) Existing Radar */}
      <ProductPerformanceRadar data={filteredData} />

      {/* 4) Existing Doughnut */}
      <CategoryDistribution data={filteredData} />

      {/* 5) Existing Bar (Revenue Comparison) */}
      <RevenueComparisonChart data={filteredData} />

      {/* 6) Existing Table */}
      <BusinessInsightsTable data={filteredData} />

      {/* 7) Existing Cross Tab */}
      <EnhancedCrossTabulation data={filteredData} />


      {/* NEW CHART #5: Profit Margin by Country */}
      <ProfitMarginByCountryChart data={filteredData} />
    </div>
  );
};

export default VisualizationDashboard;
