/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        hubtel: {
          primary: '#1B3E6B',    // Deep blue
          secondary: '#FF6B2B',  // Orange
          accent: '#00B5B4',     // Teal
          light: '#F5F7FA',      // Light background
          dark: '#1A1A1A',       // Dark text
          gray: '#718096',       // Neutral gray
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
};