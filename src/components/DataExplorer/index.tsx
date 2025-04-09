import React, { useState, useEffect } from 'react';
import { Download, BarChart4, PieChart, ArrowLeft, Filter, Search } from 'lucide-react';
import { africanBusinessData } from '../../data/BusinessData';
import ProductSelector from './ProductSelector';
import VisualizationDashboard from './VisualizationDashboard';
import { motion, AnimatePresence } from 'framer-motion';

const BusinessDataExplorer: React.FC = () => {
  // mode can be either 'product' or 'category'
  const [mode, setMode] = useState<'product' | 'category' | null>(null);
  const [selectedProducts, setSelectedProducts] = useState<string[]>([]);
  const [selectedCategories, setSelectedCategories] = useState<string[]>([]);
  const [showDashboard, setShowDashboard] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  // Hubtel brand colors
  const hubtelColors = {
    darkBlue: '#0a3055',
    orange: '#f7941d',
    teal: '#00b3a7'
  };

  const handleModeChange = (newMode: 'product' | 'category') => {
    setMode(newMode);
    // reset selections when mode changes
    setSelectedProducts([]);
    setSelectedCategories([]);
  };

  const handleViewData = () => {
    if (mode === 'product' && selectedProducts.length === 0) {
      alert('Please select at least one product.');
      return;
    }
    if (mode === 'category' && selectedCategories.length === 0) {
      alert('Please select at least one product category.');
      return;
    }
    setIsLoading(true);

    // Simulate loading
    setTimeout(() => {
      setIsLoading(false);
      setShowDashboard(true);
    }, 800);
  };

  const goBack = () => {
    setShowDashboard(false);
  };

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="p-6 max-w-6xl mx-auto"
      style={{ background: '#f8f9fa' }}
    >
      <AnimatePresence mode="wait">
        {!showDashboard ? (
          <motion.div
            key="selector"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.4 }}
            className="bg-white rounded-xl shadow-lg p-8"
          >
            <div className="flex items-center mb-6">
              <div
                className="w-10 h-10 mr-3 rounded flex items-center justify-center"
                style={{ background: hubtelColors.darkBlue }}
              >
                <BarChart4 size={24} className="text-white" />
              </div>
              <h1 className="text-3xl font-bold" style={{ color: hubtelColors.darkBlue }}>
                Business Data Explorer
              </h1>
            </div>

            <p className="mb-6 text-gray-600">
              Please select either specific products (maximum 3) or product categories (maximum 2)
              that you want to analyze.
            </p>

            <div className="grid grid-cols-2 gap-4 mb-8">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => handleModeChange('product')}
                className={`p-4 rounded-lg font-medium transition-all duration-300 flex flex-col items-center justify-center h-32`}
                style={{
                  background: mode === 'product' ? hubtelColors.darkBlue : '#f0f4f8',
                  color: mode === 'product' ? 'white' : hubtelColors.darkBlue,
                  border: `2px solid ${mode === 'product' ? hubtelColors.darkBlue : '#e2e8f0'}`
                }}
              >
                <PieChart size={32} className="mb-2" />
                <span>Select Products</span>
                <span className="text-xs mt-1 opacity-80">
                  {mode === 'product' ? `${selectedProducts.length}/3 selected` : 'Max 3'}
                </span>
              </motion.button>

              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => handleModeChange('category')}
                className={`p-4 rounded-lg font-medium transition-all duration-300 flex flex-col items-center justify-center h-32`}
                style={{
                  background: mode === 'category' ? hubtelColors.teal : '#f0f4f8',
                  color: mode === 'category' ? 'white' : hubtelColors.teal,
                  border: `2px solid ${mode === 'category' ? hubtelColors.teal : '#e2e8f0'}`
                }}
              >
                <Filter size={32} className="mb-2" />
                <span>Select Categories</span>
                <span className="text-xs mt-1 opacity-80">
                  {mode === 'category' ? `${selectedCategories.length}/2 selected` : 'Max 2'}
                </span>
              </motion.button>
            </div>

            {mode && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                transition={{ duration: 0.3 }}
              >
                <div className="mb-4">
                  <div className="relative">
                    <Search className="absolute left-3 top-3 text-gray-400" size={18} />
                    <input
                      type="text"
                      placeholder={`Search ${mode === 'product' ? 'products' : 'categories'}...`}
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2"
                      style={{
                        focusRing: mode === 'product' ? hubtelColors.darkBlue : hubtelColors.teal
                      }}
                    />
                  </div>
                </div>

                <div className="max-h-64 overflow-y-auto rounded-lg border border-gray-200 mb-6">
                  {mode === 'product' && (
                    <ProductSelector
                      data={africanBusinessData}
                      type="product"
                      selectedItems={selectedProducts}
                      setSelectedItems={setSelectedProducts}
                      maxSelection={3}
                      searchTerm={searchTerm}
                    />
                  )}
                  {mode === 'category' && (
                    <ProductSelector
                      data={africanBusinessData}
                      type="category"
                      selectedItems={selectedCategories}
                      setSelectedItems={setSelectedCategories}
                      maxSelection={2}
                      searchTerm={searchTerm}
                    />
                  )}
                </div>

                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={handleViewData}
                  disabled={isLoading}
                  className="w-full py-3 rounded-lg font-medium text-white flex items-center justify-center transition-all duration-300"
                  style={{ background: hubtelColors.orange }}
                >
                  {isLoading ? (
                    <span className="flex items-center">
                      <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                      </svg>
                      Loading...
                    </span>
                  ) : (
                    'View Data'
                  )}
                </motion.button>
              </motion.div>
            )}
          </motion.div>
        ) : (
          <motion.div
            key="dashboard"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.4 }}
          >
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={goBack}
              className="mb-4 px-4 py-2 rounded-lg inline-flex items-center"
              style={{ background: hubtelColors.darkBlue, color: 'white' }}
            >
              <ArrowLeft size={18} className="mr-2" />
              Back to Selection
            </motion.button>

            <VisualizationDashboard
              mode={mode}
              selectedProducts={selectedProducts}
              selectedCategories={selectedCategories}
              data={africanBusinessData}
              hubtelColors={hubtelColors}
            />
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};

export default BusinessDataExplorer;