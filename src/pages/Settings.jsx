import React, { useState } from 'react';
import { Save, Shield, Bell, User, Key, Smartphone } from 'lucide-react';
import './Settings.css';

const Settings = () => {
  const [activeTab, setActiveTab] = useState('profile');

  const renderPanel = () => {
    switch (activeTab) {
      case 'profile':
        return (
          <>
            <h3 className="panel-title">Profile Information</h3>
            <div className="form-group">
              <label>Full Name</label>
              <input type="text" defaultValue="Dr. Shruti Kumari" className="form-input" />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Role</label>
                <input type="text" defaultValue="Administrator" disabled className="form-input disabled" />
              </div>
              <div className="form-group">
                <label>Email Address</label>
                <input type="email" defaultValue="admin@kayakhealth.com" className="form-input" />
              </div>
            </div>
            <div className="form-group">
              <label>Department</label>
              <select className="form-input">
                <option>General Management</option>
                <option>Cardiology</option>
                <option>Neurology</option>
                <option>Pediatrics</option>
              </select>
            </div>
            <div className="form-actions">
              <button className="btn-primary" onClick={() => alert('Profile Saved!')}>
                <Save size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                Save Changes
              </button>
            </div>
          </>
        );
      case 'notifications':
        return (
          <>
            <h3 className="panel-title">Notification Preferences</h3>
            <div className="settings-list">
              <div className="setting-item">
                <div className="setting-info">
                  <h4>Email Alerts</h4>
                  <p>Receive daily digest of hospital metrics.</p>
                </div>
                <label className="switch">
                  <input type="checkbox" defaultChecked />
                  <span className="slider round"></span>
                </label>
              </div>
              <div className="setting-item">
                <div className="setting-info">
                  <h4>SMS Critical Alerts</h4>
                  <p>Instant SMS for emergency ward updates.</p>
                </div>
                <label className="switch">
                  <input type="checkbox" defaultChecked />
                  <span className="slider round"></span>
                </label>
              </div>
              <div className="setting-item">
                <div className="setting-info">
                  <h4>New Patient Registration</h4>
                  <p>Notify when a patient is admitted.</p>
                </div>
                <label className="switch">
                  <input type="checkbox" />
                  <span className="slider round"></span>
                </label>
              </div>
            </div>
            <div className="form-actions">
              <button className="btn-primary" onClick={() => alert('Preferences Updated!')}>
                Save Preferences
              </button>
            </div>
          </>
        );
      case 'security':
        return (
          <>
            <h3 className="panel-title">Security Settings</h3>
            <div className="form-group">
              <label>Current Password</label>
              <input type="password" placeholder="••••••••" className="form-input" />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>New Password</label>
                <input type="password" placeholder="••••••••" className="form-input" />
              </div>
              <div className="form-group">
                <label>Confirm Password</label>
                <input type="password" placeholder="••••••••" className="form-input" />
              </div>
            </div>
            
            <div className="divider"></div>
            
            <h3 className="panel-title mt-4">Two-Factor Authentication</h3>
            <div className="setting-item">
              <div className="setting-info">
                <div style={{display: 'flex', alignItems: 'center', gap: '8px'}}>
                  <Smartphone size={18} className="text-secondary" />
                  <h4>Use Authenticator App</h4>
                </div>
                <p>Enhance security by using an authenticator app for logins.</p>
              </div>
              <button className="btn-secondary">Enable 2FA</button>
            </div>

            <div className="form-actions">
              <button className="btn-primary" onClick={() => alert('Security details updated!')}>
                <Key size={18} style={{ marginRight: '8px', verticalAlign: 'middle' }} />
                Update Password
              </button>
            </div>
          </>
        );
      default:
        return null;
    }
  };

  return (
    <div className="settings-container">
      <header className="page-header">
        <div>
          <h1 className="page-title">System Settings</h1>
          <p className="page-subtitle">Manage preferences and configurations</p>
        </div>
      </header>

      <div className="settings-content">
        <div className="settings-sidebar">
          <button 
            className={`settings-tab ${activeTab === 'profile' ? 'active' : ''}`}
            onClick={() => setActiveTab('profile')}
          >
            <User size={18} /> Profile
          </button>
          <button 
            className={`settings-tab ${activeTab === 'notifications' ? 'active' : ''}`}
            onClick={() => setActiveTab('notifications')}
          >
            <Bell size={18} /> Notifications
          </button>
          <button 
            className={`settings-tab ${activeTab === 'security' ? 'active' : ''}`}
            onClick={() => setActiveTab('security')}
          >
            <Shield size={18} /> Security
          </button>
        </div>

        <div className="settings-panel glass-panel">
          {renderPanel()}
        </div>
      </div>
    </div>
  );
};

export default Settings;
