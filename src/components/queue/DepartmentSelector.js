// DepartmentSelector.js
import React, { useState, useEffect } from 'react';
import './DepartmentSelector.css';

const DepartmentSelector = ({ onSelectDepartment }) => {
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [hoveredCard, setHoveredCard] = useState(null);

  useEffect(() => {
    fetchDepartments();
  }, []);

  const fetchDepartments = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/departments');
      const data = await response.json();
      
      if (data.success) {
        setDepartments(data.departments || []);
      }
    } catch (error) {
      console.error('Error fetching departments:', error);
    } finally {
      setLoading(false);
    }
  };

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

  const getRoomNumber = (deptId) => {
    const roomMap = {
      1: 'Room 107',
      2: 'Room 106',
      3: 'Room 105',
      4: 'Room 104',
      5: 'Room 103',
      6: 'Seniors/PWD Area',
      7: 'Room 103',
      8: 'TB DOTS Clinic',
      9: 'Room 109',
      10: 'Room 103',
      11: 'Room 103',
      12: 'Room 103',
      13: 'Room 102',
      14: 'Room 103',
      15: 'Room 105',
      16: 'Room 103',
      17: 'Room 103',
      18: 'Room 103',
      19: 'Room 103',
      20: 'Room 104',
      21: 'Room 103',
      22: 'Room 102',
      23: 'Room 105'
    };
    return roomMap[deptId] || 'Main OPD';
  };

  const filteredDepartments = departments.filter(dept =>
    dept.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="dept-selector-container">
      <div className="dept-selector-header">
        <h1>Select Department for Queue Display</h1>
      </div>

      <div className="dept-selector-search">
        <input
          type="text"
          placeholder="Search department..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="dept-selector-search-input"
        />
      </div>

      {loading ? (
        <div className="dept-selector-loading">Loading departments...</div>
      ) : (
        <div className="dept-selector-grid">
          {filteredDepartments.map((dept) => {
            const colorHex = getColorHex(dept.queue_color);
            const roomNumber = getRoomNumber(dept.department_id);
            const isHovered = hoveredCard === dept.department_id;
            
            return (
              <div
                key={dept.department_id}
                className="dept-selector-card"
                onClick={() => onSelectDepartment(dept.department_id, dept.name, dept.queue_color)}
                onMouseEnter={() => setHoveredCard(dept.department_id)}
                onMouseLeave={() => setHoveredCard(null)}
              >
                <div className="dept-selector-card-content">
                  <div className="dept-selector-card-info">
                    <h3 style={{ color: isHovered ? colorHex : '#111827' }}>
                      {dept.name}
                    </h3>
                    <div className="dept-selector-room">
                      <svg className="dept-selector-room-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path>
                        <polyline points="9 22 9 12 15 12 15 22"></polyline>
                      </svg>
                      <span>{roomNumber}</span>
                    </div>
                    {dept.is_scheduled && (
                      <span className="dept-selector-badge">Scheduled</span>
                    )}
                  </div>
                  
                  <div 
                    className="dept-selector-color-indicator"
                    style={{ 
                      borderColor: isHovered ? colorHex : '#e5e7eb',
                      color: colorHex
                    }}
                  >
                    <div 
                      className="dept-selector-color-dot"
                      style={{ backgroundColor: colorHex }}
                    />
                    <span 
                      className="dept-selector-color-name"
                      style={{ color: isHovered ? colorHex : '#374151' }}
                    >
                      {dept.queue_color || 'Green'}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default DepartmentSelector;