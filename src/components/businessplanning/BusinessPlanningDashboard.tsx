// src/components/businessplanning/BusinessPlanningDashboard.tsx

import React, { useEffect, useMemo, useState } from 'react';
import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    LineChart,
    Line
} from 'recharts';
import { motion } from 'framer-motion';
import { africanBusinessData } from '../../data/BusinessData';

//
// Define the data type (adjust as needed).
//
interface BusinessDataItem {
    product_name: string;
    category: string;
    city: string;
    country: string;
    avg_revenue_usd: number;
    avg_profit_margin_percent: number;
    min_profit_margin_percent: number;
    max_profit_margin_percent: number;
    avg_employees: number;
    min_employees: number;
    max_employees: number;
    avg_customer_base: number;
    min_customer_base: number;
    max_customer_base: number;
    geographical_concentration_percent: number;
    min_entry_capital_usd: number;
}

//
// HUBTEL color palette
//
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

//
// Helper: Group data by city for a given dataset.
//
const groupDataByCity = (data: BusinessDataItem[]): Record<string, {
    avgEntryCapital: number;
    avgProfitMargin: number;
    avgCompetition: number;
}> => {
    const grouping: Record<string, { entryCapitals: number[]; profitMargins: number[]; competitions: number[] }> = {};
    data.forEach(item => {
        const city = item.city;
        if (!grouping[city]) {
            grouping[city] = {
                entryCapitals: [item.min_entry_capital_usd],
                profitMargins: [item.avg_profit_margin_percent],
                competitions: [item.geographical_concentration_percent],
            };
        } else {
            grouping[city].entryCapitals.push(item.min_entry_capital_usd);
            grouping[city].profitMargins.push(item.avg_profit_margin_percent);
            grouping[city].competitions.push(item.geographical_concentration_percent);
        }
    });
    const avg = (arr: number[]) => arr.reduce((sum, n) => sum + n, 0) / arr.length;
    const result: Record<string, { avgEntryCapital: number; avgProfitMargin: number; avgCompetition: number }> = {};
    Object.keys(grouping).forEach(city => {
        const group = grouping[city];
        result[city] = {
            avgEntryCapital: avg(group.entryCapitals),
            avgProfitMargin: avg(group.profitMargins),
            avgCompetition: avg(group.competitions),
        };
    });
    return result;
};

//
// New Startups: Compute city suitability score.
// We compare the user’s initial capital with the city’s average entry capital, profit margin, and competition.
// Weights: 50% capital ratio, 30% margin, 20% inverse competition.
//
const computeCitySuitability = (
    userCapital: number,
    avgEntryCapital: number,
    avgProfitMargin: number,
    avgCompetition: number
) => {
    const capitalRatio = userCapital / avgEntryCapital;
    const marginNormalized = avgProfitMargin / 100;
    const competitionNormalized = 1 - (avgCompetition / 100);
    return (capitalRatio * 0.5) + (marginNormalized * 0.3) + (competitionNormalized * 0.2);
};

//
// ScoreGuide for New Startups.
//
const ScoreGuide: React.FC = () => (
    <div className="bg-gray-50 p-4 rounded-lg text-sm text-gray-700 mt-4">
        <h3 className="font-bold mb-2">City Suitability Guidelines</h3>
        <ul className="list-disc pl-5">
            <li><strong>Score ≥ 1.0:</strong> High suitability – your capital is likely sufficient and market conditions are favorable.</li>
            <li><strong>Score 0.8–1.0:</strong> Moderate suitability – consider additional funds or plan optimization.</li>
            <li><strong>Score &lt; 0.8:</strong> Low suitability – the market may be challenging given your initial capital.</li>
        </ul>
    </div>
);

//
// Existing Startups: Group data by region (city) and compute averages.
//
const groupDataByRegion = (data: BusinessDataItem[]): Record<string, {
    avgRevenue: number;
    avgProfitMargin: number;
    count: number;
}> => {
    const groups: Record<string, { avgRevenue: number; avgProfitMargin: number; count: number }> = {};
    data.forEach(item => {
        const region = item.city;
        if (!groups[region]) {
            groups[region] = { avgRevenue: item.avg_revenue_usd, avgProfitMargin: item.avg_profit_margin_percent, count: 1 };
        } else {
            groups[region].avgRevenue += item.avg_revenue_usd;
            groups[region].avgProfitMargin += item.avg_profit_margin_percent;
            groups[region].count += 1;
        }
    });
    Object.keys(groups).forEach(region => {
        const group = groups[region];
        groups[region] = {
            avgRevenue: group.avgRevenue / group.count,
            avgProfitMargin: group.avgProfitMargin / group.count,
            count: group.count,
        };
    });
    return groups;
};

//
// Existing Startups: Compute expansion score for each region.
// Uses current revenue, target revenue, region average revenue, and profit margin.
// Higher scores indicate more promising regions.
//
const computeExpansionScore = (
    currentRevenue: number,
    targetRevenue: number,
    regionRevenue: number,
    regionProfitMargin: number
) => {
    const revenueFactor = regionRevenue / currentRevenue;
    const marginFactor = regionProfitMargin / 25; // baseline profit margin: 25%
    return (revenueFactor * 0.6) + (marginFactor * 0.4);
};

//
// ExpansionScoreGuide for Existing Startups.
//
const ExpansionScoreGuide: React.FC = () => (
    <div className="bg-gray-50 p-4 rounded-lg text-sm text-gray-700 mt-4">
        <h3 className="font-bold mb-2">Expansion Score Guidelines</h3>
        <ul className="list-disc pl-5">
            <li><strong>Score ≥ 1.5:</strong> High expansion potential – the region shows strong revenue and profit prospects.</li>
            <li><strong>Score 1.2–1.5:</strong> Moderate potential – further research is advised.</li>
            <li><strong>Score &lt; 1.2:</strong> Limited potential – the market may be challenging for significant growth.</li>
        </ul>
    </div>
);

//
// Main Component: BusinessPlanningDashboard.
// Provides a two-tab interface: "New Startups" and "Existing Startups".
// Each tab uses its own product selection state.
//
const BusinessPlanningDashboard: React.FC = () => {
    // Tab state.
    const [activeTab, setActiveTab] = useState<'new' | 'existing'>('new');

    // States for New Startups:
    const [newProduct, setNewProduct] = useState<string>('');
    const [newCountry, setNewCountry] = useState<string>('');
    const [initialCapital, setInitialCapital] = useState<number>(5000);

    // States for Existing Startups:
    const [existingProduct, setExistingProduct] = useState<string>('');
    const [existingCountry, setExistingCountry] = useState<string>(''); // can be used if needed
    const [existingRegion, setExistingRegion] = useState<string>(''); // current operating region, to be excluded from expansion
    const [currentRevenue, setCurrentRevenue] = useState<number>(10000);
    const [growthTarget, setGrowthTarget] = useState<number>(20); // percentage

    // Derived dropdown options (from the overall data):
    const productOptions = useMemo(() => {
        const setP = new Set<string>();
        africanBusinessData.forEach((item: BusinessDataItem) => setP.add(item.product_name));
        return Array.from(setP).sort();
    }, []);
    const countryOptions = useMemo(() => {
        const setC = new Set<string>();
        africanBusinessData.forEach((item: BusinessDataItem) => setC.add(item.country));
        return Array.from(setC).sort();
    }, []);

    // ---------------------
    // NEW STARTUPS Section
    // ---------------------
    const newStartupsData = useMemo(() => {
        return africanBusinessData.filter((item: BusinessDataItem) => {
            const productMatch = newProduct ? item.product_name === newProduct : true;
            const countryMatch = newCountry ? item.country === newCountry : true;
            return productMatch && countryMatch;
        });
    }, [newProduct, newCountry]);

    const cityAnalysis = useMemo(() => groupDataByCity(newStartupsData), [newStartupsData]);

    const citySuitability = useMemo(() => {
        const results: { city: string; score: number; details: { avgEntryCapital: number; avgProfitMargin: number; avgCompetition: number } }[] = [];
        Object.entries(cityAnalysis).forEach(([city, values]) => {
            const score = computeCitySuitability(initialCapital, values.avgEntryCapital, values.avgProfitMargin, values.avgCompetition);
            results.push({ city, score, details: values });
        });
        return results.sort((a, b) => b.score - a.score);
    }, [cityAnalysis, initialCapital]);

    const suitabilityChartData = useMemo(() => {
        return citySuitability.map(item => ({
            city: item.city,
            score: Number(item.score.toFixed(2))
        }));
    }, [citySuitability]);

    // ---------------------
    // EXISTING STARTUPS Section
    // ---------------------
    // Require an existing product selection.
    const targetRevenue = useMemo(() => currentRevenue * (1 + growthTarget / 100), [currentRevenue, growthTarget]);

    // Filter historical data for the selected product (for existing startups).
    const existingData = useMemo(() => {
        if (!existingProduct) return [];
        return africanBusinessData.filter((item: BusinessDataItem) => {
            const productMatch = item.product_name === existingProduct;
            const countryMatch = existingCountry ? item.country === existingCountry : true;
            return productMatch && countryMatch;
        });
    }, [existingProduct, existingCountry]);

    // Group data by region for expansion analysis.
    const regionsGrouped = useMemo(() => groupDataByRegion(existingData), [existingData]);

    const expansionSuggestions = useMemo(() => {
        if (!existingProduct) return [];
        const results: { region: string; score: number; avgRevenue: number; avgProfitMargin: number }[] = [];
        Object.entries(regionsGrouped).forEach(([region, metrics]) => {
            // Exclude current operating region if provided.
            if (existingRegion && region.toLowerCase().includes(existingRegion.toLowerCase())) return;
            const score = computeExpansionScore(currentRevenue, targetRevenue, metrics.avgRevenue, metrics.avgProfitMargin);
            results.push({ region, score, avgRevenue: metrics.avgRevenue, avgProfitMargin: metrics.avgProfitMargin });
        });
        return results.sort((a, b) => b.score - a.score).slice(0, 5);
    }, [regionsGrouped, existingProduct, existingRegion, currentRevenue, targetRevenue]);

    const expansionChartData = useMemo(() => {
        return expansionSuggestions.map(item => ({
            region: item.region,
            score: Number(item.score.toFixed(2))
        }));
    }, [expansionSuggestions]);

    return (
        <div className="p-6 max-w-5xl mx-auto space-y-8 text-gray-800">
            <h1 className="text-2xl font-bold mb-4">Business Planning Dashboard</h1>

            {/* Tab Selector */}
            <div className="flex space-x-4">
                <button
                    className={`px-4 py-2 rounded ${activeTab === 'new' ? 'bg-hubtel-primary text-white' : 'bg-gray-200 text-gray-800'}`}
                    onClick={() => setActiveTab('new')}
                >
                    New Startups
                </button>
                <button
                    className={`px-4 py-2 rounded ${activeTab === 'existing' ? 'bg-hubtel-primary text-white' : 'bg-gray-200 text-gray-800'}`}
                    onClick={() => setActiveTab('existing')}
                >
                    Existing Startups
                </button>
            </div>

            {activeTab === 'new' && (
                <>
                    {/* New Startups Inputs */}
                    <div className="bg-white rounded-lg shadow p-4">
                        <h2 className="text-xl font-semibold mb-2">Start a New Business</h2>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            <label className="block text-sm">
                                Select Product/Service:
                                <select
                                    className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                    value={newProduct}
                                    onChange={(e) => setNewProduct(e.target.value)}
                                >
                                    <option value="">-- Choose Product --</option>
                                    {productOptions.map((prod) => (
                                        <option key={prod} value={prod}>{prod}</option>
                                    ))}
                                </select>
                            </label>
                            <label className="block text-sm">
                                Select Country:
                                <select
                                    className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                    value={newCountry}
                                    onChange={(e) => setNewCountry(e.target.value)}
                                >
                                    <option value="">-- Choose Country --</option>
                                    {countryOptions.map((ctry) => (
                                        <option key={ctry} value={ctry}>{ctry}</option>
                                    ))}
                                </select>
                            </label>
                            <label className="block text-sm">
                                Initial Capital (USD):
                                <input
                                    type="number"
                                    className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                    value={initialCapital}
                                    onChange={(e) => setInitialCapital(Number(e.target.value))}
                                />
                            </label>
                        </div>
                    </div>

                    {/* New Startups: City Suitability Analysis */}
                    <div className="bg-white rounded-lg shadow p-4">
                        <h2 className="text-xl font-semibold mb-2">City Suitability Recommendations</h2>
                        {citySuitability.length === 0 ? (
                            <p className="text-sm text-gray-600">No data available for the selected options.</p>
                        ) : (
                            <>
                                {/* Table view */}
                                <table className="min-w-full text-sm border-collapse">
                                    <thead>
                                        <tr className="bg-gray-100">
                                            <th className="px-3 py-2 text-left">City</th>
                                            <th className="px-3 py-2 text-right">Avg. Entry Capital</th>
                                            <th className="px-3 py-2 text-right">Avg. Profit Margin</th>
                                            <th className="px-3 py-2 text-right">Competition</th>
                                            <th className="px-3 py-2 text-right">Suitability Score</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {citySuitability.map((item, i) => (
                                            <tr key={i} className="hover:bg-gray-50">
                                                <td className="px-3 py-2">{item.city}</td>
                                                <td className="px-3 py-2 text-right">${item.details.avgEntryCapital.toFixed(0)}</td>
                                                <td className="px-3 py-2 text-right">{item.details.avgProfitMargin.toFixed(1)}%</td>
                                                <td className="px-3 py-2 text-right">{item.details.avgCompetition.toFixed(1)}%</td>
                                                <td className="px-3 py-2 text-right">{item.score.toFixed(2)}</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>

                                {/* Bar Chart View */}
                                <div className="mt-6 h-64">
                                    <ResponsiveContainer width="100%" height="100%">
                                        <BarChart data={suitabilityChartData}>
                                            <CartesianGrid strokeDasharray="3 3" />
                                            <XAxis dataKey="city" />
                                            <YAxis label={{ value: 'Score', angle: -90, position: 'insideLeft' }} />
                                            <Tooltip />
                                            <Legend />
                                            <Bar dataKey="score" fill={HUBTEL_COLORS.teal} />
                                        </BarChart>
                                    </ResponsiveContainer>
                                </div>

                                {/* Score Interpretation Guide */}
                                <ScoreGuide />
                            </>
                        )}
                    </div>
                </>
            )}

            {activeTab === 'existing' && (
                <>
                    {/* Existing Startups: Force product selection on this tab */}
                    {!existingProduct ? (
                        <div className="bg-white rounded-lg shadow p-4">
                            <p className="text-red-600 text-sm">Please select a product for expansion analysis.</p>
                            <label className="block text-sm mt-2">
                                Select Product/Service:
                                <select
                                    className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                    value={existingProduct}
                                    onChange={(e) => setExistingProduct(e.target.value)}
                                >
                                    <option value="">-- Choose Product --</option>
                                    {productOptions.map((prod) => (
                                        <option key={prod} value={prod}>{prod}</option>
                                    ))}
                                </select>
                            </label>
                        </div>
                    ) : (
                        <>
                            {/* Existing Startups Inputs */}
                            <div className="bg-white rounded-lg shadow p-4">
                                <h2 className="text-xl font-semibold mb-2">Existing Business Expansion Planner</h2>
                                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                                    <label className="block text-sm">
                                        Current Monthly Revenue (USD):
                                        <input
                                            type="number"
                                            className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                            value={currentRevenue}
                                            onChange={(e) => setCurrentRevenue(Number(e.target.value))}
                                        />
                                    </label>
                                    <label className="block text-sm">
                                        Growth Target (% Increase):
                                        <input
                                            type="number"
                                            className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                            value={growthTarget}
                                            onChange={(e) => setGrowthTarget(Number(e.target.value))}
                                        />
                                    </label>
                                    <label className="block text-sm">
                                        Select Target Country:
                                        <select
                                            className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                            value={existingCountry}
                                            onChange={(e) => setExistingCountry(e.target.value)}
                                        >
                                            <option value="">-- Choose Country --</option>
                                            {countryOptions.map((ctry) => (
                                                <option key={ctry} value={ctry}>{ctry}</option>
                                            ))}
                                        </select>
                                    </label>
                                </div>
                                <p className="mt-2 text-sm">
                                    Your target revenue (based on your growth target) is: <strong>${targetRevenue.toLocaleString()}</strong> monthly.
                                </p>
                                <label className="block text-sm mt-4">
                                    Current Operating Region (to exclude):
                                    <input
                                        type="text"
                                        className="mt-1 block w-full border border-gray-300 rounded px-3 py-1"
                                        value={existingRegion}
                                        onChange={(e) => setExistingRegion(e.target.value)}
                                        placeholder="e.g., your current city"
                                    />
                                </label>
                            </div>

                            {/* Existing Startups: Expansion Suggestions */}
                            <div className="bg-white rounded-lg shadow p-4">
                                <h2 className="text-xl font-semibold mb-2">Expansion Suggestions by Region</h2>
                                {expansionSuggestions.length === 0 ? (
                                    <p className="text-sm text-gray-600">No expansion ideas available. Please refine your region filter.</p>
                                ) : (
                                    <>
                                        {/* Table view */}
                                        <table className="min-w-full text-sm border-collapse">
                                            <thead>
                                                <tr className="bg-gray-100">
                                                    <th className="px-3 py-2 text-left">Region</th>
                                                    <th className="px-3 py-2 text-right">Avg Revenue (USD)</th>
                                                    <th className="px-3 py-2 text-right">Avg Profit Margin</th>
                                                    <th className="px-3 py-2 text-right">Expansion Score</th>
                                                </tr>
                                            </thead>
                                            <tbody>
                                                {expansionSuggestions.map((item, i) => (
                                                    <tr key={i} className="hover:bg-gray-50">
                                                        <td className="px-3 py-2">{item.city}</td>
                                                        <td className="px-3 py-2 text-right">
                                                            {item.avgRevenue ? `$${item.avgRevenue.toFixed(0)}` : '-'}
                                                        </td>
                                                        <td className="px-3 py-2 text-right">
                                                            {item.avgProfitMargin ? `${item.avgProfitMargin.toFixed(1)}%` : '-'}
                                                        </td>
                                                        <td className="px-3 py-2 text-right">{item.score.toFixed(2)}</td>
                                                    </tr>
                                                ))}
                                            </tbody>
                                        </table>

                                        {/* Bar Chart view */}
                                        <div className="mt-6 h-64">
                                            <ResponsiveContainer width="100%" height="100%">
                                                <BarChart data={expansionChartData}>
                                                    <CartesianGrid strokeDasharray="3 3" />
                                                    <XAxis dataKey="region" />
                                                    <YAxis label={{ value: 'Expansion Score', angle: -90, position: 'insideLeft' }} />
                                                    <Tooltip />
                                                    <Legend />
                                                    <Bar dataKey="score" fill={HUBTEL_COLORS.orange} />
                                                </BarChart>
                                            </ResponsiveContainer>
                                        </div>
                                    </>
                                )}
                                <ExpansionScoreGuide />
                            </div>
                        </>
                    )}
                </>
            )}
        </div>
    );
};

export default BusinessPlanningDashboard;
