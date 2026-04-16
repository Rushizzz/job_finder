import React, { useState, useEffect } from 'react';

function App() {
  const [formData, setFormData] = useState({
    location: 'Remote',
    language: 'Python',
    experience: 'Junior'
  });
  
  const [status, setStatus] = useState({ running: false, message: 'Idle' });
  const [jobs, setJobs] = useState([]);
  const [activeTab, setActiveTab] = useState('active');

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const res = await fetch('http://localhost:8000/api/status');
        const data = await res.json();
        setStatus(data.status);
        setJobs(data.jobs);
      } catch (err) {
        console.error("Failed to fetch status:", err);
      }
    };
    
    fetchStatus();
    const interval = setInterval(fetchStatus, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleStart = async () => {
    if (status.running) return;
    try {
      await fetch('http://localhost:8000/api/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });
      setStatus(prev => ({ ...prev, running: true, message: 'Initializing crawler...' }));
    } catch (err) {
      console.error(err);
    }
  };

  const handleStop = async () => {
    try {
      await fetch('http://localhost:8000/api/stop', { method: 'POST' });
    } catch (err) {
      console.error(err);
    }
  };

  const toggleApply = async (link, applied) => {
    try {
      await fetch('http://localhost:8000/api/apply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ link, applied })
      });
      // Optimistic update
      setJobs(jobs.map(j => j.link === link ? { ...j, applied } : j));
    } catch (err) {
      console.error(err);
    }
  };

  const updateStatus = async (link, newStatus) => {
    try {
      await fetch('http://localhost:8000/api/update_status', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ link, status: newStatus })
      });
      setJobs(jobs.map(j => j.link === link ? { ...j, status: newStatus } : j));
    } catch (err) {
      console.error(err);
    }
  };

  const clearTab = async (tabToClear) => {
    try {
      await fetch('http://localhost:8000/api/clear_tab', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tab: tabToClear })
      });
      setJobs(prev => prev.map(j => {
        const s = j.status || 'active';
        if (tabToClear === 'active' && s === 'active') return { ...j, status: 'hidden' };
        if (tabToClear === 'saved' && s === 'saved') return { ...j, status: 'hidden' };
        return j;
      }));
    } catch (err) {
      console.error(err);
    }
  };

  const displayedJobs = jobs.filter(j => {
    const s = j.status || 'active';
    if (activeTab === 'active') return s === 'active';
    if (activeTab === 'saved') return s === 'saved';
    return false;
  });

  return (
    <div className="app-container">
      <div className="header">
        <h1>Autonomous Job Finder</h1>
        <p>Powered by local Llama3 and your browser session</p>
      </div>

      <div className="glass-panel">
        <div className="controls-grid">
          <div className="input-group">
            <label>Target Location</label>
            <input 
              name="location" 
              value={formData.location} 
              onChange={handleInputChange}
              placeholder="e.g. Remote, San Francisco" 
            />
          </div>
          <div className="input-group">
            <label>Programming Language</label>
            <input 
              name="language" 
              value={formData.language} 
              onChange={handleInputChange}
              placeholder="e.g. Python, React" 
            />
          </div>
          <div className="input-group">
            <label>Experience Level</label>
            <input 
              name="experience" 
              value={formData.experience} 
              onChange={handleInputChange}
              placeholder="e.g. Junior, 3 Years" 
            />
          </div>
        </div>
        
        <div className="actions">
          {!status.running ? (
            <button className="btn btn-primary" onClick={handleStart}>
              Initialize Search
            </button>
          ) : (
            <button className="btn btn-danger" onClick={handleStop}>
              Stop Search Engine
            </button>
          )}
        </div>

        <div className="status-bar">
          <div className={`pulse-indicator ${status.running ? '' : 'idle'}`}></div>
          <div className="status-text">{status.message}</div>
        </div>
      </div>

      <div className="jobs-container">
        <div className="tabs">
          <button className={`tab ${activeTab === 'active' ? 'active' : ''}`} onClick={() => setActiveTab('active')}>Active Search</button>
          <button className={`tab ${activeTab === 'saved' ? 'active' : ''}`} onClick={() => setActiveTab('saved')}>Saved Vault</button>
        </div>
        
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', marginTop: '1.5rem' }}>
          <h2 style={{ color: '#f8fafc', margin: 0 }}>
            {activeTab === 'active' ? 'Found Opportunities' : 'Saved Jobs'} ({displayedJobs.length})
          </h2>
          {displayedJobs.length > 0 && (
            <button className="btn btn-danger" style={{ padding: '0.4rem 1rem', fontSize: '0.9rem' }} onClick={() => clearTab(activeTab)}>
              Empty List
            </button>
          )}
        </div>
        <div className="jobs-grid">
          {displayedJobs.map((job, i) => (
            <div className="job-card" key={i} style={{ opacity: job.applied ? 0.6 : 1 }}>
              <div className="job-title">{job.title}</div>
              <div className="job-company">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path><polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline><line x1="12" y1="22.08" x2="12" y2="12"></line></svg>
                {job.company}
              </div>
              <div className="job-footer">
                <label className="checkbox-wrapper">
                  <input 
                    type="checkbox" 
                    checked={!!job.applied} 
                    onChange={(e) => toggleApply(job.link, e.target.checked)} 
                  />
                  <span>Applied</span>
                </label>
                <div className="job-actions">
                  {job.status !== 'saved' && (
                    <button className="btn-icon" title="Save Job" onClick={() => updateStatus(job.link, 'saved')}>💾</button>
                  )}
                  <button className="btn-icon" title="Remove Job" onClick={() => updateStatus(job.link, 'hidden')}>❌</button>
                  <a href={`https://www.google.com/search?q=${encodeURIComponent(`${job.company} ${job.title}`)}`} target="_blank" rel="noopener noreferrer" className="job-link">
                    View &rarr;
                  </a>
                </div>
              </div>
            </div>
          ))}
          {displayedJobs.length === 0 && !status.running && (
            <p style={{ color: 'var(--text-muted)' }}>No jobs here yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
