import React, { useState } from 'react';
import { Search, Filter, MoreVertical, Plus, Trash2, X } from 'lucide-react';
import './Patients.css';

const initialPatientsData = [
  { id: '1021', name: 'Robert Fox', age: 45, diagnosis: 'Hypertension', status: 'Stable', admitDate: '2023-10-15' },
  { id: '1022', name: 'Annette Black', age: 32, diagnosis: 'Type 2 Diabetes', status: 'Critical', admitDate: '2023-10-21' },
  { id: '1023', name: 'Bessie Cooper', age: 67, diagnosis: 'Cardiac Arrest', status: 'Stable', admitDate: '2023-10-22' },
  { id: '1024', name: 'Cody Fisher', age: 28, diagnosis: 'Pneumonia', status: 'Recovering', admitDate: '2023-10-25' },
  { id: '1025', name: 'Eleanor Pena', age: 54, diagnosis: 'Fracture', status: 'Stable', admitDate: '2023-10-26' },
  { id: '1026', name: 'Wade Warren', age: 41, diagnosis: 'Migraine', status: 'Recovering', admitDate: '2023-10-28' },
];

const Patients = () => {
  const [patients, setPatients] = useState(initialPatientsData);
  const [searchTerm, setSearchTerm] = useState('');
  const [showAddModal, setShowAddModal] = useState(false);
  const [newPatient, setNewPatient] = useState({ name: '', age: '', diagnosis: '', status: 'Stable', admitDate: '' });

  const filteredPatients = patients.filter(patient => 
    patient.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
    patient.diagnosis.toLowerCase().includes(searchTerm.toLowerCase()) ||
    patient.id.includes(searchTerm)
  );

  const handleDelete = (id) => {
    if (window.confirm("Are you sure you want to dismiss this patient?")) {
      setPatients(patients.filter(p => p.id !== id));
    }
  };

  const handleAddPatient = (e) => {
    e.preventDefault();
    if (!newPatient.name || !newPatient.age || !newPatient.diagnosis || !newPatient.admitDate) {
      alert("Please fill all details.");
      return;
    }
    const newId = (Math.floor(Math.random() * 9000) + 1000).toString();
    setPatients([{ ...newPatient, id: newId }, ...patients]);
    setShowAddModal(false);
    setNewPatient({ name: '', age: '', diagnosis: '', status: 'Stable', admitDate: '' });
  };

  return (
    <div className="patients-container">
      <header className="page-header">
        <div>
          <h1 className="page-title">Patient Directory</h1>
          <p className="page-subtitle">Manage and view patient records</p>
        </div>
        <div className="header-actions">
          <div className="search-bar">
            <Search size={18} />
            <input 
              type="text" 
              placeholder="Search name or ID..." 
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <button className="btn-primary" onClick={() => setShowAddModal(true)}>
            <Plus size={18} style={{ marginRight: '6px', verticalAlign: 'middle' }} /> Add Patient
          </button>
        </div>
      </header>

      <div className="table-container glass-panel">
        <table className="patients-table">
          <thead>
            <tr>
              <th>Patient ID</th>
              <th>Name</th>
              <th>Age</th>
              <th>Diagnosis</th>
              <th>Status</th>
              <th>Admit Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredPatients.length > 0 ? filteredPatients.map((patient) => (
              <tr key={patient.id}>
                <td>#{patient.id}</td>
                <td className="patient-name">{patient.name}</td>
                <td>{patient.age}</td>
                <td>{patient.diagnosis}</td>
                <td>
                  <span className={`status-badge ${patient.status.toLowerCase()}`}>
                    {patient.status}
                  </span>
                </td>
                <td>{patient.admitDate}</td>
                <td>
                  <button className="icon-btn text-danger" onClick={() => handleDelete(patient.id)} title="Delete Patient">
                    <Trash2 size={16} />
                  </button>
                  <button className="icon-btn" title="Options">
                    <MoreVertical size={16} />
                  </button>
                </td>
              </tr>
            )) : (
              <tr>
                <td colSpan="7" style={{ textAlign: 'center', padding: '32px', color: 'var(--text-muted)' }}>
                  No patients found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {showAddModal && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel animate-fade-in">
            <div className="modal-header">
              <h2>Add New Patient</h2>
              <button className="icon-btn" onClick={() => setShowAddModal(false)}><X size={20} /></button>
            </div>
            <form onSubmit={handleAddPatient} className="modal-body">
              <div className="form-group">
                <label>Full Name</label>
                <input type="text" className="form-input" value={newPatient.name} onChange={e => setNewPatient({...newPatient, name: e.target.value})} required />
              </div>
              <div className="form-row">
                <div className="form-group">
                  <label>Age</label>
                  <input type="number" className="form-input" value={newPatient.age} onChange={e => setNewPatient({...newPatient, age: e.target.value})} required />
                </div>
                <div className="form-group">
                  <label>Admit Date</label>
                  <input type="date" className="form-input" value={newPatient.admitDate} onChange={e => setNewPatient({...newPatient, admitDate: e.target.value})} required />
                </div>
              </div>
              <div className="form-group">
                <label>Diagnosis</label>
                <input type="text" className="form-input" value={newPatient.diagnosis} onChange={e => setNewPatient({...newPatient, diagnosis: e.target.value})} required />
              </div>
              <div className="form-group">
                <label>Status</label>
                <select className="form-input" value={newPatient.status} onChange={e => setNewPatient({...newPatient, status: e.target.value})}>
                  <option value="Stable">Stable</option>
                  <option value="Recovering">Recovering</option>
                  <option value="Critical">Critical</option>
                </select>
              </div>
              <div className="form-actions" style={{ marginTop: '20px' }}>
                <button type="button" className="settings-tab" onClick={() => setShowAddModal(false)} style={{ marginRight: '10px' }}>Cancel</button>
                <button type="submit" className="btn-primary">Save Patient</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Patients;
