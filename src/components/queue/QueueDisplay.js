// QueueDisplay.js - Premium Minimal Design with Dynamic Colors
import React, { useState, useEffect } from 'react';
import './QueueDisplay.css';

const QueueDisplay = ({ departmentId, departmentName, departmentColor }) => {
  const [queueData, setQueueData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [currentTime, setCurrentTime] = useState(new Date());

  // Color mapping for department colors
  const getColorHex = (colorName) => {
    const colorMap = {
      'Cyan': '#06b6d4',
      'Pink': '#ec4899',
      'Green': '#22c55e',
      'Yellow': '#eab308',
      'Purple': '#a855f7',
      'Blue': '#3b82f6',
      'Gray': '#6b7280',
      'Orange': '#f97316',
      'White': '#64748b',
      'Light Blue': '#7dd3fc',
      'Maroon': '#991b1b',
      'Brown': '#92400e',
      'Red': '#ef4444',
      'Teal': '#14b8a6',
      'Navy': '#1e40af',
      'Lime': '#84cc16',
      'Olive': '#65a30d',
      'Violet': '#8b5cf6',
      'Coral': '#fb7185',
      'Sky Blue': '#38bdf8',
      'Indigo': '#6366f1',
      'Magenta': '#d946ef',
      'Crimson': '#dc2626'
    };
    return colorMap[colorName] || '#1a672a';
  };

  // Apply dynamic color theme
  useEffect(() => {
    if (departmentColor) {
      const primaryColor = getColorHex(departmentColor);
      document.documentElement.style.setProperty('--queue-primary', primaryColor);
    }
  }, [departmentColor]);

  // Update time every second
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  // Fetch queue data
  useEffect(() => {
    fetchQueueData();
    const interval = setInterval(fetchQueueData, 5000);

    return () => clearInterval(interval);
  }, [departmentId]);

  const fetchQueueData = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/queue/display/${departmentId}`);
      const data = await response.json();

      if (data.success) {
        setQueueData(data);
        setError(null);
      } else {
        setError(data.message || 'Failed to fetch queue data');
      }
    } catch (err) {
      console.error('Error fetching queue data:', err);
      setError('Unable to connect to server');
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (date) => {
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: true
    });
  };

  const formatDate = (date) => {
    return date.toLocaleDateString('en-US', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  if (loading) {
    return (
      <div className="queue-display-fullscreen">
        <div className="queue-loading">
          <div className="queue-loading-spinner"></div>
          <p>Loading queue display...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="queue-display-fullscreen">
        <div className="queue-error">
          <div className="queue-error-icon">⚠️</div>
          <h2>Connection Error</h2>
          <p>{error}</p>
          <p className="queue-error-hint">Retrying automatically...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="queue-display-fullscreen">
      {/* Header */}
      <header className="queue-header">
        <div className="queue-header-left">
          <h1 
            className="queue-department-name"
            style={{ color: getColorHex(departmentColor) }}
          >
            {departmentName}
          </h1>
        </div>
        
        <div className="queue-header-right">
          <div className="queue-datetime">
            <div className="queue-time">{formatTime(currentTime)}</div>
            <div className="queue-date">{formatDate(currentTime)}</div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="queue-main-content">
        {/* Now Consulting Section */}
        <section className="queue-now-serving">
          <h2 className="queue-section-title">Now Consulting</h2>
          
          {queueData?.current ? (
            <div className="queue-current-display">
              <div className="queue-current-number">
                {queueData.current.queue_no}
              </div>
              <div className="queue-current-label">
                Please proceed to consultation room
              </div>
            </div>
          ) : (
            <div className="queue-no-patient">
              <div className="queue-no-patient-text">
                No patient currently being consulted
              </div>
            </div>
          )}
        </section>

        {/* Waiting Section */}
        <section className="queue-waiting-section">
          <h2 className="queue-section-title">
            Waiting ({queueData?.waiting?.length || 0})
          </h2>
          
          {queueData?.waiting && queueData.waiting.length > 0 ? (
            <div className="queue-waiting-grid">
              {queueData.waiting.map((patient, index) => (
                <div
                  key={patient.queue_id}
                  className={`queue-waiting-card ${index === 0 ? 'next-patient' : ''}`}
                >
                  {index === 0 && <span className="queue-next-badge">Next</span>}
                  {patient.status === 'scheduled' && (
                    <span className="queue-scheduled-tag">Scheduled</span>
                  )}
                  
                  <div className="queue-waiting-number">
                    {patient.queue_no}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="queue-no-waiting">
              <div className="queue-no-waiting-text">
                No patients waiting
              </div>
            </div>
          )}
        </section>
      </main>

      {/* Refresh Indicator */}
      <div className="queue-refresh-indicator">
        <div className="queue-refresh-dot"></div>
        <span>Auto-refreshing</span>
      </div>
    </div>
  );
};

export default QueueDisplay;