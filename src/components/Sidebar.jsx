import React from 'react';
import { LayoutDashboard, Users, Activity, Settings, ActivitySquare } from 'lucide-react';
import './Sidebar.css';

const Sidebar = ({ activePage, setActivePage }) => {
  const navItems = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard },
    { id: 'patients', label: 'Patients', icon: Users },
    { id: 'analytics', label: 'Analytics', icon: Activity },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside className="sidebar animate-fade-in">
      <div className="sidebar-header">
        <ActivitySquare className="logo-icon" size={32} />
        <h2 className="logo-text">Kayak</h2>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              className={`nav-item ${activePage === item.id ? 'active' : ''}`}
              onClick={() => setActivePage(item.id)}
            >
              <Icon size={20} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <div className="user-profile">
          <img src="https://i.pravatar.cc/150?img=32" alt="User" className="avatar" />
          <div className="user-info">
            <span className="user-name">Dr. Shruti</span>
            <span className="user-role">Administrator</span>
          </div>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
