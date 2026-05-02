import React from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { Activity, Users, AlertCircle, Clock } from 'lucide-react';
import './Overview.css';

const data = [
  { name: 'Mon', patients: 400, waitTime: 240 },
  { name: 'Tue', patients: 300, waitTime: 139 },
  { name: 'Wed', patients: 520, waitTime: 380 },
  { name: 'Thu', patients: 278, waitTime: 190 },
  { name: 'Fri', patients: 189, waitTime: 120 },
  { name: 'Sat', patients: 239, waitTime: 150 },
  { name: 'Sun', patients: 349, waitTime: 210 },
];

const StatCard = ({ title, value, icon: Icon, trend, type }) => (
  <div className="stat-card glass-panel">
    <div className="stat-header">
      <div>
        <h3 className="stat-title">{title}</h3>
        <p className="stat-value">{value}</p>
      </div>
      <div className={`stat-icon-wrapper ${type}`}>
        <Icon size={24} />
      </div>
    </div>
    <div className="stat-footer">
      <span className={`trend ${trend.startsWith('+') ? 'positive' : 'negative'}`}>
        {trend}
      </span>
      <span className="trend-label">vs last week</span>
    </div>
  </div>
);

const Overview = () => {
  return (
    <div className="overview-container">
      <header className="page-header">
        <div>
          <h1 className="page-title">Intelligence Dashboard</h1>
          <p className="page-subtitle">Real-time health center analytics</p>
        </div>
        <button className="btn-primary">Generate Report</button>
      </header>

      <div className="stats-grid">
        <StatCard title="Total Patients" value="2,420" icon={Users} trend="+12.5%" type="primary" />
        <StatCard title="Avg Wait Time" value="18m" icon={Clock} trend="-4.2%" type="success" />
        <StatCard title="Active Staff" value="142" icon={Activity} trend="+2.1%" type="secondary" />
        <StatCard title="Critical Alerts" value="3" icon={AlertCircle} trend="-2" type="danger" />
      </div>

      <div className="charts-grid">
        <div className="chart-card glass-panel">
          <h3 className="chart-title">Patient Inflow</h3>
          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorPatients" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="var(--primary)" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="var(--primary)" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--panel-border)" vertical={false}/>
                <XAxis dataKey="name" stroke="var(--text-muted)" fontSize={12} tickLine={false} axisLine={false}/>
                <YAxis stroke="var(--text-muted)" fontSize={12} tickLine={false} axisLine={false}/>
                <Tooltip contentStyle={{ background: '#ffffff', border: '1px solid var(--panel-border)', borderRadius: '8px', color: 'var(--text-main)' }} />
                <Area type="monotone" dataKey="patients" stroke="var(--primary)" strokeWidth={3} fillOpacity={1} fill="url(#colorPatients)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="chart-card glass-panel">
          <h3 className="chart-title">Wait Time Trends (mins)</h3>
          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--panel-border)" vertical={false}/>
                <XAxis dataKey="name" stroke="var(--text-muted)" fontSize={12} tickLine={false} axisLine={false}/>
                <YAxis stroke="var(--text-muted)" fontSize={12} tickLine={false} axisLine={false}/>
                <Tooltip cursor={{fill: 'rgba(0,0,0,0.05)'}} contentStyle={{ background: '#ffffff', border: '1px solid var(--panel-border)', borderRadius: '8px', color: 'var(--text-main)' }} />
                <Bar dataKey="waitTime" fill="var(--secondary)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Overview;
