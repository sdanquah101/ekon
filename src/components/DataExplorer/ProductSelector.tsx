// ProductSelector.tsx
import React from 'react';

interface ProductSelectorProps {
  data: any[];
  type: 'product' | 'category';
  selectedItems: string[];
  setSelectedItems: (items: string[]) => void;
  maxSelection: number;
}

const ProductSelector: React.FC<ProductSelectorProps> = ({
  data,
  type,
  selectedItems,
  setSelectedItems,
  maxSelection,
}) => {
  // Derive unique options based on type
  const options =
    type === 'product'
      ? Array.from(new Set(data.map((item) => item.product_name)))
      : Array.from(new Set(data.map((item) => item.category)));

  const handleSelectionChange = (value: string) => {
    let newSelection;
    if (selectedItems.includes(value)) {
      newSelection = selectedItems.filter((item) => item !== value);
    } else {
      if (selectedItems.length < maxSelection) {
        newSelection = [...selectedItems, value];
      } else {
        alert(`You can select a maximum of ${maxSelection} ${type === 'product' ? 'products' : 'categories'}.`);
        return;
      }
    }
    setSelectedItems(newSelection);
  };

  return (
    <div className="mt-4">
      <ul className="space-y-2">
        {options.map((option) => (
          <li key={option}>
            <label className="flex items-center space-x-2">
              <input
                type="checkbox"
                checked={selectedItems.includes(option)}
                onChange={() => handleSelectionChange(option)}
              />
              <span className="text-gray-800">{option}</span>
            </label>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default ProductSelector;
