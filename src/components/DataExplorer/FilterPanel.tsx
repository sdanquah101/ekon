import React from 'react';
import { Filter, X } from 'lucide-react';
import { Disclosure } from '@headlessui/react';

interface FilterOption {
  id: string;
  label: string;
  options: string[];
}

interface FilterPanelProps {
  filters: FilterOption[];
  selectedFilters: Record<string, string[]>;
  onFilterChange: (filterId: string, values: string[]) => void;
}

const FilterPanel: React.FC<FilterPanelProps> = ({
  filters,
  selectedFilters,
  onFilterChange,
}) => {
  return (
    <div className="bg-white rounded-lg shadow-sm p-4 space-y-4">
      <div className="flex items-center justify-between border-b pb-4">
        <div className="flex items-center space-x-2">
          <Filter size={20} className="text-hubtel-primary" />
          <h3 className="font-semibold text-hubtel-dark">Filters</h3>
        </div>
        <button
          onClick={() => Object.keys(selectedFilters).forEach(key => onFilterChange(key, []))}
          className="text-sm text-hubtel-gray hover:text-hubtel-primary flex items-center space-x-1"
        >
          <X size={16} />
          <span>Clear all</span>
        </button>
      </div>

      <div className="space-y-2">
        {filters.map((filter) => (
          <Disclosure key={filter.id}>
            {({ open }) => (
              <>
                <Disclosure.Button className="flex justify-between w-full px-4 py-2 text-sm font-medium text-left text-hubtel-dark hover:bg-hubtel-light rounded-lg">
                  <span>{filter.label}</span>
                  <span className="text-hubtel-gray">
                    {selectedFilters[filter.id]?.length || 0} selected
                  </span>
                </Disclosure.Button>
                <Disclosure.Panel className="px-4 pt-2 pb-4 space-y-2">
                  {filter.options.map((option) => (
                    <label
                      key={option}
                      className="flex items-center space-x-2 text-sm"
                    >
                      <input
                        type="checkbox"
                        checked={selectedFilters[filter.id]?.includes(option)}
                        onChange={(e) => {
                          const currentSelected = selectedFilters[filter.id] || [];
                          const newSelected = e.target.checked
                            ? [...currentSelected, option]
                            : currentSelected.filter((item) => item !== option);
                          onFilterChange(filter.id, newSelected);
                        }}
                        className="rounded text-hubtel-secondary focus:ring-hubtel-secondary"
                      />
                      <span className="text-hubtel-dark">{option}</span>
                    </label>
                  ))}
                </Disclosure.Panel>
              </>
            )}
          </Disclosure>
        ))}
      </div>
    </div>
  );
};

export default FilterPanel;