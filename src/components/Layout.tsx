import React from 'react';
import { Menu, Home, Users, Database, FileBarChart, Settings, ClipboardList } from 'lucide-react';
import { View } from '../App';

interface LayoutProps {
  children: React.ReactNode;
  currentView: View;
  onViewChange: (view: View) => void;
}

const Layout: React.FC<LayoutProps> = ({ children, currentView, onViewChange }) => {
  const getPageTitle = () => {
    switch (currentView) {
      case 'dashboard':
        return 'Dashboard';
      case 'explorer':
        return 'Data Explorer';
      case 'persona':
        return 'Consumer Insights';
      case 'planning':
        return 'Business Planning';
      default:
        return 'Dashboard';
    }
  };

  return (
    <div className="flex h-screen bg-hubtel-light">
      {/* Sidebar */}
      <div className="w-64 bg-hubtel-primary text-white">
        <div className="p-4">
          <h1 className="text-2xl font-bold">Ekon Market Intelligence</h1>
        </div>
        <nav className="mt-8">
          <NavItem
            icon={<Home size={20} />}
            label="Dashboard"
            active={currentView === 'dashboard'}
            onClick={() => onViewChange('dashboard')}
          />
          <NavItem
            icon={<Database size={20} />}
            label="Data Explorer"
            active={currentView === 'explorer'}
            onClick={() => onViewChange('explorer')}
          />
          <NavItem
            icon={<Users size={20} />}
            label="Consumer Insights"
            active={currentView === 'persona'}
            onClick={() => onViewChange('persona')}
          />
          <NavItem
            icon={<ClipboardList size={20} />}
            label="Planning"
            active={currentView === 'planning'}
            onClick={() => onViewChange('planning')}
          />
        </nav>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-auto">
        <header className="bg-white shadow-sm">
          <div className="px-6 py-4">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-hubtel-dark">{getPageTitle()}</h2>
              <div className="flex items-center space-x-4">
                <button className="px-4 py-2 text-white bg-hubtel-secondary rounded-lg hover:bg-opacity-90">
                  Export Data
                </button>
              </div>
            </div>
          </div>
        </header>
        <main className="p-6">{children}</main>
      </div>
    </div>
  );
};

interface NavItemProps {
  icon: React.ReactNode;
  label: string;
  active?: boolean;
  onClick: () => void;
}

const NavItem: React.FC<NavItemProps> = ({ icon, label, active, onClick }) => {
  return (
    <button
      onClick={onClick}
      className={`flex items-center space-x-3 px-6 py-3 text-sm w-full text-left ${active
        ? 'bg-white bg-opacity-10 border-l-4 border-hubtel-secondary'
        : 'hover:bg-white hover:bg-opacity-5'
        }`}
    >
      {icon}
      <span>{label}</span>
    </button>
  );
};

export default Layout;
