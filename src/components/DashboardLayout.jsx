import React, { useState } from 'react';
import Sidebar from './Sidebar';
import Overview from '../pages/Overview';
import Patients from '../pages/Patients';
import Analytics from '../pages/Analytics';
import Settings from '../pages/Settings';
import './DashboardLayout.css';

const DashboardLayout = () => {
  const [activePage, setActivePage] = useState('overview');

  const renderPage = () => {
    switch (activePage) {
      case 'overview':
        return <Overview />;
      case 'patients':
        return <Patients />;
      case 'analytics':
        return <Analytics />;
      case 'settings':
        return <Settings />;
      default:
        return <Overview />;
    }
  };

  return (
    <div className="layout-wrapper">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />
      <main className="main-content animate-fade-in">
        {renderPage()}
      </main>
    </div>
  );
};

export default DashboardLayout;
