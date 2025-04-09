import React, { useState, useEffect, useMemo } from 'react';

// -------------- NEW: Leaflet imports --------------
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import L from 'leaflet';

// -------------- Recharts imports --------------
import {
    BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid,
    Tooltip, Legend, ResponsiveContainer, Treemap, TooltipProps
} from 'recharts';

// -------------- React Icons (or lucide) --------------
import {
    Users, MapPin, ShoppingBag, Target, TrendingUp, AlertTriangle,
    Filter, Globe, Info
} from 'lucide-react';

// -------------- Our data & types --------------
import { consumerProfiles } from '../../data/ConsumerProfile'; // Adjust path if needed

interface ConsumerProfile {
    consumer_id: string;
    gender: string;
    income_level: string;
    country: string;
    city: string;
    purchase_frequency: string;
    purchased_products: string[];
    purchase_purpose: string;
    desired_daily_purchases: string[];
    desired_weekly_purchases: string[];
    desired_monthly_purchases: string[];
    reason_for_unmet_needs: string | null;
}

// -------------- Hubtel Color Palette --------------
const HUBTEL_COLORS = {
    RED: '#E41E26',
    BLUE: '#007AFF',
    DARK_GREY: '#333333',
    LIGHT_GREY: '#f3f4f6',
    WHITE: '#FFFFFF',
    RED_LIGHT: '#fecaca',
    BLUE_LIGHT: '#dbeafe',
    BLUE_DARK: '#1e40af',
    RED_DARK: '#b91c1c',
};

// Example palettes (you can expand or tweak as needed)
const PALETTE_GENDER = [HUBTEL_COLORS.BLUE, HUBTEL_COLORS.RED, HUBTEL_COLORS.DARK_GREY];
const PALETTE_PURPOSE = [HUBTEL_COLORS.RED, HUBTEL_COLORS.BLUE, HUBTEL_COLORS.DARK_GREY];
const PALETTE_REASONS = [HUBTEL_COLORS.RED, HUBTEL_COLORS.BLUE, HUBTEL_COLORS.DARK_GREY, '#9ca3af'];
const PALETTE_COPURCHASE = [
    HUBTEL_COLORS.RED,
    HUBTEL_COLORS.BLUE,
    HUBTEL_COLORS.DARK_GREY,
    HUBTEL_COLORS.RED_LIGHT,
    HUBTEL_COLORS.BLUE_LIGHT,
    '#fb923c',
    '#a855f7',
    '#22c55e'
];

// -------------- City Coordinates for Markers --------------
const cityCoordinates: Record<string, { lat: number; lon: number }> = {
    'Accra': { lat: 5.6, lon: -0.2 },
    'Kumasi': { lat: 6.69, lon: -1.62 },
    'Takoradi': { lat: 4.88, lon: -1.75 },
    'Tema': { lat: 5.67, lon: -0.01 },
    'Cape Coast': { lat: 5.10, lon: -1.24 },
    'Tamale': { lat: 9.4, lon: -0.83 },

    'Lagos': { lat: 6.52, lon: 3.38 },
    'Abuja': { lat: 9.08, lon: 7.49 },
    'Kano': { lat: 12.0, lon: 8.52 },
    'Ibadan': { lat: 7.37, lon: 3.94 },
    'Port Harcourt': { lat: 4.81, lon: 7.01 },
    'Benin City': { lat: 6.33, lon: 5.63 },
    'Kaduna': { lat: 10.52, lon: 7.44 },

    'Johannesburg': { lat: -26.20, lon: 28.04 },
    'Cape Town': { lat: -33.92, lon: 18.42 },
    'Durban': { lat: -29.86, lon: 31.03 },
    'Pretoria': { lat: -25.74, lon: 28.18 },
    'Port Elizabeth': { lat: -33.96, lon: 25.60 },
    'Bloemfontein': { lat: -29.12, lon: 26.21 },
    'East London': { lat: -33.01, lon: 27.87 },

    'Cairo': { lat: 30.04, lon: 31.23 },
    'Alexandria': { lat: 31.20, lon: 29.92 },
    'Giza': { lat: 30.01, lon: 31.21 },
    'Luxor': { lat: 25.68, lon: 32.63 },
    'Aswan': { lat: 24.08, lon: 32.89 },
    'Shubra El Kheima': { lat: 30.12, lon: 31.24 },

    'Abidjan': { lat: 5.36, lon: -4.01 },
    'Yamoussoukro': { lat: 6.82, lon: -5.27 },
    'Bouaké': { lat: 7.69, lon: -5.03 },
    'Daloa': { lat: 6.87, lon: -6.45 },
    'San-Pédro': { lat: 4.76, lon: -6.65 },
    'Korhogo': { lat: 9.45, lon: -5.63 },
};

// -------------- Utility Functions --------------
type AggregatedDataItem = {
    name: string;
    value: number;      // raw count
    percentage: number; // % of relevant total
    fill?: string;      // color for charts
};

const getAllUniqueProducts = (profiles: ConsumerProfile[]): string[] => {
    const productSet = new Set<string>();
    profiles.forEach(profile => {
        profile.purchased_products?.forEach(p => productSet.add(p));
        profile.desired_daily_purchases?.forEach(p => productSet.add(p));
        profile.desired_weekly_purchases?.forEach(p => productSet.add(p));
        profile.desired_monthly_purchases?.forEach(p => productSet.add(p));
    });
    return Array.from(productSet).sort();
};

const getAllUniqueCountries = (profiles: ConsumerProfile[]): string[] => {
    const countrySet = new Set<string>();
    profiles.forEach(profile => {
        if (profile.country) countrySet.add(profile.country);
    });
    return Array.from(countrySet).sort();
};

const assignColors = (data: AggregatedDataItem[], palette: string[]): AggregatedDataItem[] => {
    return data.map((item, index) => ({
        ...item,
        fill: palette[index % palette.length]
    }));
};

// -------------- Recharts Custom Renderers --------------
const renderCustomizedLabel = (props: any) => {
    const { cx, cy, midAngle, innerRadius, outerRadius, percent, name } = props;
    const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
    const x = cx + (radius + 15) * Math.cos(-midAngle * Math.PI / 180);
    const y = cy + (radius + 15) * Math.sin(-midAngle * Math.PI / 180);
    const percentageValue = (percent * 100).toFixed(0);

    // Hide labels for very small slices
    if (percent < 0.04) return null;

    // Truncate if name is too long
    const truncatedName = name.length > 15 ? name.substring(0, 12) + '...' : name;

    return (
        <text
            x={x}
            y={y}
            fill={HUBTEL_COLORS.DARK_GREY}
            textAnchor={x > cx ? 'start' : 'end'}
            dominantBaseline="central"
            fontSize={11}
            fontWeight="500"
        >
            {`${truncatedName} ${percentageValue}%`}
        </text>
    );
};

const CustomTooltip = ({ active, payload }: TooltipProps<number, string>) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload as AggregatedDataItem;
        return (
            <div className="bg-gray-900 text-white p-3 rounded shadow-lg text-sm opacity-90 border border-gray-700">
                <p className="font-bold mb-1" style={{ color: HUBTEL_COLORS.BLUE }}>{data.name}</p>
                <p><span className="font-semibold">Count:</span> {data.value?.toLocaleString()}</p>
                <p><span className="font-semibold">Percent:</span> {data.percentage?.toFixed(1)}%</p>
            </div>
        );
    }
    return null;
};

const CopurchaseTooltip = ({ active, payload }: TooltipProps<number, string>) => {
    if (active && payload && payload.length) {
        const itemData = payload[0].payload as AggregatedDataItem;
        return (
            <div className="bg-gray-900 text-white p-3 rounded shadow-lg text-sm opacity-90 border border-gray-700">
                <p className="font-bold mb-1" style={{ color: HUBTEL_COLORS.RED }}>{itemData.name}</p>
                <p><span className="font-semibold">Times Bought Together:</span> {itemData.value.toLocaleString()}</p>
                <p><span className="font-semibold">% of Purchasers Also Bought:</span> {itemData.percentage.toFixed(1)}%</p>
            </div>
        );
    }
    return null;
};

// Treemap custom rectangle
const CustomizedTreeMapContent = (props: any) => {
    const { x, y, width, height, name, value, percentage, fill } = props;
    if (width < 20 || height < 15) return null;

    // Determine text color (light/dark) based on fill brightness
    const hexToRgb = (hex: string) => {
        const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
        return result
            ? {
                r: parseInt(result[1], 16),
                g: parseInt(result[2], 16),
                b: parseInt(result[3], 16),
            }
            : null;
    };
    const rgb = hexToRgb(fill || '#8884d8');
    let textColor = HUBTEL_COLORS.WHITE;
    if (rgb) {
        const brightness = (rgb.r * 299 + rgb.g * 587 + rgb.b * 114) / 1000;
        textColor = brightness > 150 ? HUBTEL_COLORS.DARK_GREY : HUBTEL_COLORS.WHITE;
    }

    return (
        <g>
            <rect
                x={x}
                y={y}
                width={width}
                height={height}
                style={{
                    fill: fill,
                    stroke: HUBTEL_COLORS.WHITE,
                    strokeWidth: 2,
                }}
                rx={3}
                ry={3}
            />
            {width > 60 && height > 20 && (
                <text
                    x={x + width / 2}
                    y={y + height / 2 + 4}
                    textAnchor="middle"
                    fill={textColor}
                    fontSize={10}
                    fontWeight="500"
                >
                    {name}
                </text>
            )}
            {width > 60 && height > 40 && (
                <text
                    x={x + width / 2}
                    y={y + height / 2 + 16}
                    textAnchor="middle"
                    fill={textColor}
                    fontSize={9}
                    fontWeight="normal"
                    style={{ opacity: 0.9 }}
                >
                    ({percentage?.toFixed(0)}%)
                </text>
            )}
        </g>
    );
};

// -------------- Data shape for final processed results --------------
interface ProcessedData {
    totalPurchasers: number;
    totalDesirers: number;
    purchaseAnalysis: {
        byGender: AggregatedDataItem[];
        byCountry: AggregatedDataItem[];
        byIncome: AggregatedDataItem[];
        byCity: AggregatedDataItem[];
        byFrequencyProxy: AggregatedDataItem[];
        byPurposeProxy: AggregatedDataItem[];
    };
    coPurchaseAnalysis: AggregatedDataItem[];
    desirabilityAnalysis: {
        reasonBreakdown: AggregatedDataItem[];
    };
    // -------------- NEW: Additional aggregates for extra charts --------------
    overallProductPopularity: AggregatedDataItem[];           // All purchased products
    purchaseFrequencyByGender: Record<string, AggregatedDataItem[]>;
    purchasePurposeByIncome: Record<string, AggregatedDataItem[]>;
    averagePurchasesByCity: AggregatedDataItem[];
    dailyWeeklyMonthlyCounts: { daily: number; weekly: number; monthly: number };
}

// -------------- Main Component --------------
const ProductInsightsDashboard: React.FC = () => {
    const [selectedProduct, setSelectedProduct] = useState<string | null>(null);
    const [countryFilter, setCountryFilter] = useState<string | null>(null);
    const [processedData, setProcessedData] = useState<ProcessedData | null>(null);
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);

    const uniqueProducts = useMemo(() => getAllUniqueProducts(consumerProfiles), []);
    const uniqueCountries = useMemo(() => getAllUniqueCountries(consumerProfiles), []);

    // -------------- Data Processing --------------
    useEffect(() => {
        if (!selectedProduct) {
            setProcessedData(null);
            setCountryFilter(null); // reset country filter each time user picks a new product
            return;
        }

        setLoading(true);
        setError(null);
        setProcessedData(null);

        const timer = setTimeout(() => {
            try {
                // 1) Filter by Country if needed
                let filteredProfiles = consumerProfiles;
                if (countryFilter) {
                    filteredProfiles = filteredProfiles.filter(p => p.country === countryFilter);
                }

                if (filteredProfiles.length === 0) {
                    setError(
                        `No consumer data matches the current filters${countryFilter ? ` (Country: ${countryFilter})` : ''
                        }.`
                    );
                    setLoading(false);
                    return;
                }

                // 2) Identify who purchased the selected product
                const purchasers = filteredProfiles.filter(p => p.purchased_products?.includes(selectedProduct));
                const totalPurchasers = purchasers.length;

                // 3) Identify who desires the selected product
                const desirerIds = new Set<string>();
                filteredProfiles.forEach(p => {
                    const desires = [
                        ...(p.desired_daily_purchases || []),
                        ...(p.desired_weekly_purchases || []),
                        ...(p.desired_monthly_purchases || [])
                    ];
                    if (desires.includes(selectedProduct)) {
                        desirerIds.add(p.consumer_id);
                    }
                });
                const totalDesirers = desirerIds.size;

                // 4) Non-purchasing desirers
                const nonPurchasingDesirerIds = new Set<string>(
                    [...desirerIds].filter(id => !purchasers.some(p => p.consumer_id === id))
                );
                const nonPurchasingDesirers = filteredProfiles.filter(p =>
                    nonPurchasingDesirerIds.has(p.consumer_id)
                );

                if (totalPurchasers === 0 && totalDesirers === 0) {
                    setError(`No purchase or desire data found for "${selectedProduct}" with the current filters.`);
                    setLoading(false);
                    return;
                }

                // 5) Aggregation helper
                const aggregate = (
                    key: keyof Pick<
                        ConsumerProfile,
                        'gender' | 'country' | 'income_level' | 'city' | 'purchase_frequency' | 'purchase_purpose'
                    >,
                    data: ConsumerProfile[],
                    total: number
                ): AggregatedDataItem[] => {
                    if (total === 0) return [];
                    const counts: Record<string, number> = {};
                    data.forEach(p => {
                        const value = p[key] || 'Unknown';
                        const groupName = value.trim() !== '' ? value : 'Unknown';
                        counts[groupName] = (counts[groupName] || 0) + 1;
                    });
                    return Object.entries(counts)
                        .map(([name, value]) => ({
                            name,
                            value,
                            percentage: total > 0 ? (value / total) * 100 : 0
                        }))
                        .sort((a, b) => b.value - a.value);
                };

                // 6) Co-purchase
                const coPurchaseCounts: Record<string, number> = {};
                purchasers.forEach(p => {
                    p.purchased_products.forEach(otherProd => {
                        if (otherProd !== selectedProduct) {
                            coPurchaseCounts[otherProd] = (coPurchaseCounts[otherProd] || 0) + 1;
                        }
                    });
                });
                const coPurchaseAnalysis = Object.entries(coPurchaseCounts)
                    .map(([name, value]) => ({
                        name,
                        value,
                        percentage: totalPurchasers ? (value / totalPurchasers) * 100 : 0
                    }))
                    .sort((a, b) => b.value - a.value)
                    .slice(0, 8); // top 8

                // 7) Reason breakdown among non-purchasing desirers
                const reasonCounts: Record<string, number> = {};
                nonPurchasingDesirers.forEach(p => {
                    const reason = p.reason_for_unmet_needs || 'None Specified';
                    reasonCounts[reason] = (reasonCounts[reason] || 0) + 1;
                });
                const reasonBreakdown = Object.entries(reasonCounts)
                    .map(([name, value]) => ({
                        name,
                        value,
                        percentage: nonPurchasingDesirers.length
                            ? (value / nonPurchasingDesirers.length) * 100
                            : 0
                    }))
                    .filter(item => item.value > 0)
                    .sort((a, b) => b.value - a.value);

                // -------------- (NEW) Additional Aggregations --------------

                // (A) Overall Product Popularity (among the filtered group)
                // This shows which products are purchased the most in the entire filteredProfiles (not just for selectedProduct).
                const overallCounts: Record<string, number> = {};
                filteredProfiles.forEach(profile => {
                    profile.purchased_products.forEach(prod => {
                        overallCounts[prod] = (overallCounts[prod] || 0) + 1;
                    });
                });
                // Convert to AggregatedDataItem
                const totalPurchasesInFilter = Object.values(overallCounts).reduce((a, b) => a + b, 0);
                const overallProductPopularity = Object.entries(overallCounts)
                    .map(([name, count]) => ({
                        name,
                        value: count,
                        percentage: totalPurchasesInFilter
                            ? (count / totalPurchasesInFilter) * 100
                            : 0,
                    }))
                    .sort((a, b) => b.value - a.value)
                    .slice(0, 12); // maybe top 12 for demonstration

                // (B) Purchase Frequency by Gender
                // We want to see how many times each frequency is used per gender
                // data shape: { [gender]: [ {name= frequency, value=..., % }, ...] }
                const genders = Array.from(new Set(filteredProfiles.map(p => p.gender || 'Unknown')));
                const purchaseFrequencyByGender: Record<string, AggregatedDataItem[]> = {};
                genders.forEach(gender => {
                    const subset = filteredProfiles.filter(p => p.gender === gender);
                    const freqAgg = aggregate('purchase_frequency', subset, subset.length);
                    purchaseFrequencyByGender[gender] = freqAgg;
                });

                // (C) Purchase Purpose by Income
                // data shape: { [income_level]: [ {name= purpose, value=..., %}, ... ] }
                const incomes = Array.from(new Set(filteredProfiles.map(p => p.income_level || 'Unknown')));
                const purchasePurposeByIncome: Record<string, AggregatedDataItem[]> = {};
                incomes.forEach(level => {
                    const subset = filteredProfiles.filter(p => p.income_level === level);
                    const purposeAgg = aggregate('purchase_purpose', subset, subset.length);
                    purchasePurposeByIncome[level] = purposeAgg;
                });

                // (D) Average # of purchased products by city
                // We sum up purchased products per city, then average it over the # of consumers in that city
                const cityGroups: Record<string, { totalPurchases: number; consumerCount: number }> = {};
                filteredProfiles.forEach(p => {
                    const cty = p.city || 'Unknown';
                    if (!cityGroups[cty]) {
                        cityGroups[cty] = { totalPurchases: 0, consumerCount: 0 };
                    }
                    cityGroups[cty].totalPurchases += p.purchased_products.length;
                    cityGroups[cty].consumerCount += 1;
                });
                const averagePurchasesByCity = Object.entries(cityGroups)
                    .map(([city, data]) => {
                        const avg = data.consumerCount > 0 ? data.totalPurchases / data.consumerCount : 0;
                        return {
                            name: city,
                            value: parseFloat(avg.toFixed(2)),
                            percentage: 0 // not a % chart
                        };
                    })
                    .sort((a, b) => b.value - a.value)
                    .slice(0, 10); // top 10

                // (E) Daily vs Weekly vs Monthly desired items (just counts)
                let dailyCount = 0, weeklyCount = 0, monthlyCount = 0;
                filteredProfiles.forEach(p => {
                    dailyCount += p.desired_daily_purchases.length;
                    weeklyCount += p.desired_weekly_purchases.length;
                    monthlyCount += p.desired_monthly_purchases.length;
                });

                // -------------- Final Data Assembly --------------
                const finalData: ProcessedData = {
                    totalPurchasers,
                    totalDesirers,
                    purchaseAnalysis: {
                        byGender: assignColors(aggregate('gender', purchasers, totalPurchasers), PALETTE_GENDER),
                        byCountry: aggregate('country', purchasers, totalPurchasers),
                        byIncome: aggregate('income_level', purchasers, totalPurchasers),
                        byCity: aggregate('city', purchasers, totalPurchasers),
                        byFrequencyProxy: aggregate('purchase_frequency', purchasers, totalPurchasers),
                        byPurposeProxy: assignColors(aggregate('purchase_purpose', purchasers, totalPurchasers), PALETTE_PURPOSE),
                    },
                    coPurchaseAnalysis: assignColors(coPurchaseAnalysis, PALETTE_COPURCHASE),
                    desirabilityAnalysis: {
                        reasonBreakdown: assignColors(reasonBreakdown, PALETTE_REASONS),
                    },
                    overallProductPopularity: overallProductPopularity,
                    purchaseFrequencyByGender,
                    purchasePurposeByIncome,
                    averagePurchasesByCity,
                    dailyWeeklyMonthlyCounts: {
                        daily: dailyCount,
                        weekly: weeklyCount,
                        monthly: monthlyCount,
                    },
                };
                setProcessedData(finalData);
            } catch (err: any) {
                console.error('Error processing data:', err);
                setError(`Failed to process data for "${selectedProduct}". See console for details.`);
            } finally {
                setLoading(false);
            }
        }, 400);

        return () => clearTimeout(timer);
    }, [selectedProduct, countryFilter]);

    // -------------- Render --------------
    return (
        <div className="p-4 md:p-6 bg-gradient-to-br from-gray-50 to-gray-200 min-h-screen font-sans">
            <h1 className="text-2xl lg:text-3xl font-bold text-hubtel-dark mb-6 flex items-center gap-2">
                <ShoppingBag className="text-hubtel-red" /> Product Consumer Insights
            </h1>

            {/* Controls */}
            <div className="mb-8 grid grid-cols-1 md:grid-cols-2 gap-6 sticky top-0 z-10 bg-gradient-to-br from-gray-50 to-gray-200 py-4 -mt-4 md:-mt-6 -mx-4 md:-mx-6 px-4 md:px-6 shadow-sm">
                {/* Product Selector */}
                <div className="bg-white p-4 rounded-lg shadow-md border border-gray-200">
                    <label htmlFor="product-select" className="block text-sm font-medium text-gray-700 mb-2">
                        Select Product/Service
                    </label>
                    <select
                        id="product-select"
                        value={selectedProduct || ''}
                        onChange={(e) => setSelectedProduct(e.target.value || null)}
                        className="w-full rounded-md border-gray-300 shadow-sm focus:border-hubtel-red focus:ring focus:ring-hubtel-red focus:ring-opacity-50"
                    >
                        <option value="">-- Choose a Product --</option>
                        {uniqueProducts.map(product => (
                            <option key={product} value={product}>
                                {product}
                            </option>
                        ))}
                    </select>
                </div>
                {/* Country Filter */}
                <div className="bg-white p-4 rounded-lg shadow-md border border-gray-200">
                    <label
                        htmlFor="country-filter"
                        className="block text-sm font-medium text-gray-700 mb-2 flex items-center gap-1"
                    >
                        <Filter size={14} /> Filter by Country
                    </label>
                    <select
                        id="country-filter"
                        value={countryFilter || ''}
                        onChange={(e) => setCountryFilter(e.target.value || null)}
                        className="w-full rounded-md border-gray-300 shadow-sm focus:border-hubtel-blue focus:ring focus:ring-hubtel-blue focus:ring-opacity-50"
                        disabled={!selectedProduct || loading}
                    >
                        <option value="">-- All Countries --</option>
                        {uniqueCountries.map(country => (
                            <option key={country} value={country}>
                                {country}
                            </option>
                        ))}
                    </select>
                </div>
            </div>

            {/* Loading / Error / Placeholder states */}
            {loading && <LoadingSpinner product={selectedProduct} />}
            {error && <ErrorMessage message={error} />}
            {!loading && !error && !selectedProduct && <PlaceholderMessage />}

            {/* If we have valid data, show charts */}
            {processedData && !loading && !error && selectedProduct && (
                <div className="space-y-10">
                    {/* Purchase Analysis */}
                    <SectionCard icon={Users} title={`Purchase Analysis: ${selectedProduct}${countryFilter ? ` (${countryFilter})` : ''}`}>
                        <div className="flex flex-wrap gap-4 mb-6">
                            <SummaryStat
                                label="Total Purchasers (Filtered)"
                                value={processedData.totalPurchasers}
                                icon={Users}
                                color="blue"
                            />
                            <SummaryStat
                                label="Total Desirers (Filtered)"
                                value={processedData.totalDesirers}
                                icon={Target}
                                color="green"
                            />
                        </div>

                        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6 lg:gap-8">
                            {/* Gender Distribution */}
                            <ChartCard title="Gender Distribution">
                                <ResponsiveContainer width="100%" height={300}>
                                    <PieChart>
                                        <Pie
                                            data={processedData.purchaseAnalysis.byGender}
                                            dataKey="percentage"
                                            nameKey="name"
                                            cx="50%"
                                            cy="50%"
                                            innerRadius={65}
                                            outerRadius={100}
                                            paddingAngle={3}
                                            labelLine={false}
                                            label={renderCustomizedLabel}
                                        >
                                            {processedData.purchaseAnalysis.byGender.map((entry, index) => (
                                                <Cell
                                                    key={`gender-cell-${index}`}
                                                    fill={entry.fill || HUBTEL_COLORS.LIGHT_GREY}
                                                    stroke={HUBTEL_COLORS.WHITE}
                                                    strokeWidth={1}
                                                />
                                            ))}
                                        </Pie>
                                        <Tooltip content={<CustomTooltip />} />
                                        <Legend iconType="circle" wrapperStyle={{ bottom: 0 }} />
                                    </PieChart>
                                </ResponsiveContainer>
                            </ChartCard>

                            {/* Income Distribution */}
                            <ChartCard title="Income Level Distribution">
                                <ResponsiveContainer width="100%" height={300}>
                                    <BarChart
                                        data={processedData.purchaseAnalysis.byIncome}
                                        margin={{ top: 10, right: 5, left: -10, bottom: 50 }}
                                    >
                                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e5e7eb" />
                                        <XAxis
                                            dataKey="name"
                                            angle={-35}
                                            textAnchor="end"
                                            height={60}
                                            tick={{ fontSize: 10 }}
                                            interval={0}
                                        />
                                        <YAxis unit="%" tick={{ fontSize: 10 }} />
                                        <Tooltip content={<CustomTooltip />} />
                                        <Bar dataKey="percentage" name="Percentage" radius={[4, 4, 0, 0]} fill={HUBTEL_COLORS.BLUE}>
                                            {/* If you want dynamic colors per bar, you can do a <Cell> map like we do in the Pie */}
                                        </Bar>
                                    </BarChart>
                                </ResponsiveContainer>
                            </ChartCard>

                            {/* Purchase Purpose */}
                            <ChartCard title="Purchase Purpose (Overall)">
                                <ResponsiveContainer width="100%" height={300}>
                                    <PieChart>
                                        <Pie
                                            data={processedData.purchaseAnalysis.byPurposeProxy}
                                            dataKey="percentage"
                                            nameKey="name"
                                            cx="50%"
                                            cy="50%"
                                            innerRadius={65}
                                            outerRadius={100}
                                            paddingAngle={3}
                                            labelLine={false}
                                            label={renderCustomizedLabel}
                                        >
                                            {processedData.purchaseAnalysis.byPurposeProxy.map((entry, index) => (
                                                <Cell
                                                    key={`purpose-cell-${index}`}
                                                    fill={entry.fill || HUBTEL_COLORS.LIGHT_GREY}
                                                    stroke={HUBTEL_COLORS.WHITE}
                                                    strokeWidth={1}
                                                />
                                            ))}
                                        </Pie>
                                        <Tooltip content={<CustomTooltip />} />
                                        <Legend iconType="circle" wrapperStyle={{ bottom: 0 }} />
                                    </PieChart>
                                </ResponsiveContainer>
                            </ChartCard>

                            {/* Geographic Distribution with Leaflet */}
                            <ChartCard title="Geographic Distribution" fullWidth>
                                <p className="text-xs text-center text-gray-500 mb-3">
                                    Showing city-level markers of purchasers for <strong>{selectedProduct}</strong>.
                                </p>
                                <div className="relative w-full h-96">
                                    <MapContainer
                                        center={[9, 20]} // A rough center for Africa
                                        zoom={3}
                                        scrollWheelZoom={false}
                                        style={{ width: '100%', height: '100%' }}
                                    >
                                        <TileLayer
                                            // You may need a valid tile provider here:
                                            // e.g. "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                            attribution='&copy; <a href="https://osm.org/copyright">OpenStreetMap</a> contributors'
                                            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                        />
                                        {/* We'll place circle markers for city-level distribution of *purchasers* */}
                                        {processedData.purchaseAnalysis.byCity.map(cityItem => {
                                            const coords = cityCoordinates[cityItem.name];
                                            if (!coords) return null;
                                            // We can scale the radius by the # of purchasers in that city
                                            const radius = Math.max(4, Math.sqrt(cityItem.value) * 2); // you can adjust formula
                                            return (
                                                <CircleMarker
                                                    key={cityItem.name}
                                                    center={[coords.lat, coords.lon]}
                                                    radius={radius}
                                                    pathOptions={{
                                                        color: HUBTEL_COLORS.RED,
                                                        fillColor: HUBTEL_COLORS.RED_LIGHT,
                                                        fillOpacity: 0.7,
                                                    }}
                                                >
                                                    <Popup>
                                                        <div style={{ fontSize: '0.9rem' }}>
                                                            <strong>{cityItem.name}</strong>
                                                            <br />
                                                            Purchasers: {cityItem.value}
                                                            <br />
                                                            (~{cityItem.percentage.toFixed(1)}%)
                                                        </div>
                                                    </Popup>
                                                </CircleMarker>
                                            );
                                        })}
                                    </MapContainer>
                                </div>
                            </ChartCard>
                        </div>
                    </SectionCard>

                    {/* Frequently Bought Together */}
                    <SectionCard icon={TrendingUp} title="Frequently Bought Together">
                        {processedData.coPurchaseAnalysis.length > 0 ? (
                            <ChartCard title={`Top ${processedData.coPurchaseAnalysis.length} Items Purchased Alongside ${selectedProduct}`}>
                                <ResponsiveContainer width="100%" height={400}>
                                    <Treemap
                                        data={processedData.coPurchaseAnalysis}
                                        dataKey="value"
                                        ratio={16 / 9}
                                        stroke={HUBTEL_COLORS.WHITE}
                                        fill={HUBTEL_COLORS.BLUE_LIGHT}
                                        content={<CustomizedTreeMapContent />}
                                        isAnimationActive
                                        animationDuration={600}
                                        animationEasing="ease-out"
                                    >
                                        <Tooltip content={<CopurchaseTooltip />} />
                                    </Treemap>
                                </ResponsiveContainer>
                            </ChartCard>
                        ) : (
                            <p className="text-gray-600 p-4 text-center">
                                No significant co-purchase data found for this product with current filters.
                            </p>
                        )}
                    </SectionCard>

                    {/* Product Desirability */}
                    <SectionCard icon={Target} title="Product Desirability">
                        {processedData.desirabilityAnalysis.reasonBreakdown.length > 0 ? (
                            <ChartCard title="Reason for Not Purchasing (Among Desirers)">
                                <p className="text-xs text-center text-gray-500 mb-3">
                                    (Based on consumers desiring this product but not purchasing it)
                                </p>
                                <ResponsiveContainer width="100%" height={300}>
                                    <PieChart>
                                        <Pie
                                            data={processedData.desirabilityAnalysis.reasonBreakdown}
                                            dataKey="percentage"
                                            nameKey="name"
                                            cx="50%"
                                            cy="50%"
                                            innerRadius={65}
                                            outerRadius={100}
                                            paddingAngle={3}
                                            labelLine={false}
                                            label={renderCustomizedLabel}
                                        >
                                            {processedData.desirabilityAnalysis.reasonBreakdown.map((entry, index) => (
                                                <Cell
                                                    key={`reason-cell-${index}`}
                                                    fill={entry.fill || HUBTEL_COLORS.LIGHT_GREY}
                                                    stroke={HUBTEL_COLORS.WHITE}
                                                    strokeWidth={1}
                                                />
                                            ))}
                                        </Pie>
                                        <Tooltip content={<CustomTooltip />} />
                                        <Legend iconType="circle" wrapperStyle={{ bottom: 0 }} />
                                    </PieChart>
                                </ResponsiveContainer>
                            </ChartCard>
                        ) : (
                            <p className="text-gray-600 p-4 text-center">
                                No reasons cited by non-purchasing desirers, or all desirers purchased the product.
                            </p>
                        )}
                    </SectionCard>

                    {/* ---------------- NEW ADDITIONAL CHARTS (5 examples) ---------------- */}

                    {/* (1) Overall Product Popularity */}
                    <SectionCard icon={ShoppingBag} title="Overall Product Popularity in Filtered Data">
                        <ChartCard title="Top Purchased Products (in current filter)">
                            <ResponsiveContainer width="100%" height={300}>
                                <BarChart
                                    data={processedData.overallProductPopularity}
                                    margin={{ top: 10, right: 5, left: -10, bottom: 50 }}
                                >
                                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e5e7eb" />
                                    <XAxis
                                        dataKey="name"
                                        angle={-35}
                                        textAnchor="end"
                                        height={60}
                                        tick={{ fontSize: 10 }}
                                        interval={0}
                                    />
                                    <YAxis tick={{ fontSize: 10 }} />
                                    <Tooltip content={<CustomTooltip />} />
                                    <Legend />
                                    <Bar dataKey="value" name="Purchases" fill={HUBTEL_COLORS.RED}>
                                        {/* You could add Cells for custom coloring if you like */}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </ChartCard>
                    </SectionCard>

                    {/* (2) Purchase Frequency by Gender */}
                    <SectionCard icon={Users} title="Purchase Frequency by Gender">
                        <p className="text-xs text-gray-500 mb-3">
                            Each chart shows frequency distribution for a particular gender group.
                        </p>
                        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                            {Object.entries(processedData.purchaseFrequencyByGender).map(([gender, items]) => (
                                <ChartCard key={gender} title={`Gender: ${gender}`}>
                                    <ResponsiveContainer width="100%" height={280}>
                                        <PieChart>
                                            <Pie
                                                data={items}
                                                dataKey="percentage"
                                                nameKey="name"
                                                cx="50%"
                                                cy="50%"
                                                innerRadius={60}
                                                outerRadius={90}
                                                paddingAngle={3}
                                                labelLine={false}
                                                label={renderCustomizedLabel}
                                            >
                                                {items.map((entry, i) => (
                                                    <Cell
                                                        key={`freq-gender-${gender}-${i}`}
                                                        fill={PALETTE_GENDER[i % PALETTE_GENDER.length]}
                                                        stroke={HUBTEL_COLORS.WHITE}
                                                        strokeWidth={1}
                                                    />
                                                ))}
                                            </Pie>
                                            <Tooltip content={<CustomTooltip />} />
                                            <Legend iconType="circle" wrapperStyle={{ bottom: 0 }} />
                                        </PieChart>
                                    </ResponsiveContainer>
                                </ChartCard>
                            ))}
                        </div>
                    </SectionCard>

                    {/* (3) Purchase Purpose by Income Level */}
                    <SectionCard icon={Info} title="Purchase Purpose by Income Level">
                        <p className="text-xs text-gray-500 mb-3">
                            Bar charts showing distribution of purchase purposes across each income bracket.
                        </p>
                        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
                            {Object.entries(processedData.purchasePurposeByIncome).map(([income, items]) => (
                                <ChartCard key={income} title={`Income: ${income}`}>
                                    <ResponsiveContainer width="100%" height={280}>
                                        <BarChart data={items}>
                                            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e5e7eb" />
                                            <XAxis dataKey="name" hide />
                                            <YAxis unit="%" />
                                            <Tooltip content={<CustomTooltip />} />
                                            <Bar dataKey="percentage" name="% of group" fill={HUBTEL_COLORS.BLUE_DARK} />
                                        </BarChart>
                                    </ResponsiveContainer>
                                    {/* If needed: label the items below the chart */}
                                    <div className="flex flex-wrap gap-1 mt-2 text-xs">
                                        {items.map((item) => (
                                            <span
                                                key={item.name}
                                                className="px-1 bg-gray-100 border border-gray-200 rounded"
                                            >
                                                {item.name} ({item.percentage.toFixed(1)}%)
                                            </span>
                                        ))}
                                    </div>
                                </ChartCard>
                            ))}
                        </div>
                    </SectionCard>

                    {/* (4) Average # of Purchased Products by City */}
                    <SectionCard icon={MapPin} title="Average Purchased Products by City">
                        <ChartCard title="Top 10 Cities (Avg # of Items Purchased per Consumer)">
                            <ResponsiveContainer width="100%" height={300}>
                                <BarChart data={processedData.averagePurchasesByCity}>
                                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e5e7eb" />
                                    <XAxis dataKey="name" angle={-35} textAnchor="end" height={60} tick={{ fontSize: 10 }} interval={0} />
                                    <YAxis tick={{ fontSize: 10 }} />
                                    <Tooltip
                                        content={({ active, payload }) => {
                                            if (active && payload && payload.length) {
                                                const d = payload[0].payload;
                                                return (
                                                    <div className="bg-gray-900 text-white p-2 rounded text-xs">
                                                        <strong>{d.name}</strong>: {d.value} avg
                                                    </div>
                                                );
                                            }
                                            return null;
                                        }}
                                    />
                                    <Bar dataKey="value" name="Avg Items" fill={HUBTEL_COLORS.RED}>
                                        {/* Optionally custom <Cell> per bar */}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                        </ChartCard>
                    </SectionCard>

                    {/* (5) Desired Purchases: Daily vs Weekly vs Monthly */}
                    <SectionCard icon={Target} title="Desired Purchases Distribution">
                        <ChartCard title="Daily / Weekly / Monthly Desired Items">
                            <ResponsiveContainer width="100%" height={300}>
                                <PieChart>
                                    <Pie
                                        data={[
                                            { name: 'Daily', value: processedData.dailyWeeklyMonthlyCounts.daily },
                                            { name: 'Weekly', value: processedData.dailyWeeklyMonthlyCounts.weekly },
                                            { name: 'Monthly', value: processedData.dailyWeeklyMonthlyCounts.monthly },
                                        ]}
                                        dataKey="value"
                                        nameKey="name"
                                        cx="50%"
                                        cy="50%"
                                        innerRadius={70}
                                        outerRadius={100}
                                        labelLine={false}
                                        label={renderCustomizedLabel}
                                    >
                                        <Cell fill={HUBTEL_COLORS.BLUE_LIGHT} stroke={HUBTEL_COLORS.WHITE} strokeWidth={1} />
                                        <Cell fill={HUBTEL_COLORS.BLUE_DARK} stroke={HUBTEL_COLORS.WHITE} strokeWidth={1} />
                                        <Cell fill={HUBTEL_COLORS.RED_LIGHT} stroke={HUBTEL_COLORS.WHITE} strokeWidth={1} />
                                    </Pie>
                                    <Tooltip
                                        content={({ active, payload }) => {
                                            if (active && payload && payload.length) {
                                                return (
                                                    <div className="bg-gray-900 text-white p-3 rounded text-sm border border-gray-700">
                                                        <strong>{payload[0].name}</strong>: {payload[0].value}
                                                    </div>
                                                );
                                            }
                                            return null;
                                        }}
                                    />
                                    <Legend iconType="circle" wrapperStyle={{ bottom: 0 }} />
                                </PieChart>
                            </ResponsiveContainer>
                        </ChartCard>
                    </SectionCard>
                </div>
            )}
        </div>
    );
};

// -------------- Helper UI Components --------------
const SectionCard: React.FC<{
    icon: React.ElementType;
    title: string;
    children: React.ReactNode;
}> = ({ icon: Icon, title, children }) => (
    <section className="bg-white p-5 md:p-6 rounded-xl shadow-lg border border-gray-200/80 overflow-hidden">
        <h2 className="text-xl font-semibold text-hubtel-dark mb-5 pb-3 border-b border-gray-200 flex items-center gap-3">
            <Icon className="text-hubtel-red" size={24} strokeWidth={2.5} /> {title}
        </h2>
        {children}
    </section>
);

const ChartCard: React.FC<{
    title: string;
    children: React.ReactNode;
    fullWidth?: boolean;
}> = ({ title, children, fullWidth }) => (
    <div
        className={`border border-gray-200 bg-gradient-to-br from-white to-gray-50 p-4 rounded-lg shadow-sm min-h-[350px] flex flex-col ${fullWidth ? 'lg:col-span-2 xl:col-span-3' : ''
            }`}
    >
        <h3 className="text-base font-medium text-gray-600 mb-4 text-center">{title}</h3>
        <div className="flex-grow w-full h-full">{children}</div>
    </div>
);

const SummaryStat: React.FC<{
    label: string;
    value: number | string;
    icon: React.ElementType;
    color: 'blue' | 'green' | 'red';
}> = ({ label, value, icon: Icon, color }) => {
    const colorClasses = {
        blue: {
            bg: 'bg-blue-50',
            border: 'border-blue-200',
            text: 'text-blue-800',
            value: 'text-hubtel-blue',
        },
        green: {
            bg: 'bg-green-50',
            border: 'border-green-200',
            text: 'text-green-800',
            value: 'text-green-600',
        },
        red: {
            bg: 'bg-red-50',
            border: 'border-red-200',
            text: 'text-red-800',
            value: 'text-hubtel-red',
        },
    };
    const styles = colorClasses[color];
    return (
        <div
            className={`${styles.bg} border ${styles.border} p-4 rounded-lg inline-flex items-center gap-4 shadow-sm min-w-[200px]`}
        >
            <Icon className={styles.value} size={28} strokeWidth={2.5} />
            <div>
                <div className={`text-xs font-medium ${styles.text} uppercase tracking-wider`}>
                    {label}
                </div>
                <div className={`text-3xl font-bold ${styles.value}`}>
                    {typeof value === 'number' ? value.toLocaleString() : value}
                </div>
            </div>
        </div>
    );
};

const LoadingSpinner: React.FC<{ product: string | null }> = ({ product }) => (
    <div className="text-center py-16 text-hubtel-blue">
        <div className="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-hubtel-blue mx-auto mb-3" />
        Loading insights{product ? ` for "${product}"` : ''}...
    </div>
);

const ErrorMessage: React.FC<{ message: string }> = ({ message }) => (
    <div className="text-center py-10 text-red-800 bg-red-100 p-5 rounded-lg shadow border border-red-200 flex items-center justify-center gap-3">
        <AlertTriangle size={24} className="text-hubtel-red" />
        <strong className="text-hubtel-red">Error:</strong> {message}
    </div>
);

const PlaceholderMessage: React.FC = () => (
    <div className="text-center py-16 text-gray-500 bg-white p-6 rounded-lg shadow border border-gray-200">
        <ShoppingBag size={32} className="mx-auto mb-3 text-gray-400" />
        Please select a product above to view detailed consumer insights.
    </div>
);

export default ProductInsightsDashboard;
