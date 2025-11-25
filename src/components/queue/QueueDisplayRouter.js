import React, { useState, useEffect } from 'react';
import QueueDisplay from './QueueDisplay';
import DepartmentSelector from './DepartmentSelector';

const QueueDisplayRouter = () => {
  const [selectedDepartment, setSelectedDepartment] = useState(null);
  const [departmentName, setDepartmentName] = useState('');
  const [departmentColor, setDepartmentColor] = useState(''); // ADD THIS LINE

  // Check if department is saved in localStorage
  useEffect(() => {
    const savedDeptId = localStorage.getItem('queueDisplayDepartmentId');
    const savedDeptName = localStorage.getItem('queueDisplayDepartmentName');
    const savedDeptColor = localStorage.getItem('queueDisplayDepartmentColor'); // ADD THIS LINE
    
    if (savedDeptId && savedDeptName) {
      setSelectedDepartment(parseInt(savedDeptId));
      setDepartmentName(savedDeptName);
      setDepartmentColor(savedDeptColor || 'Green'); // ADD THIS LINE
    }
  }, []);

  // MODIFY THIS FUNCTION to accept 3 parameters
  const handleSelectDepartment = (deptId, deptName, deptColor) => {
    setSelectedDepartment(deptId);
    setDepartmentName(deptName);
    setDepartmentColor(deptColor); // ADD THIS LINE
    
    // Save to localStorage for persistence
    localStorage.setItem('queueDisplayDepartmentId', deptId);
    localStorage.setItem('queueDisplayDepartmentName', deptName);
    localStorage.setItem('queueDisplayDepartmentColor', deptColor); // ADD THIS LINE
  };

  const handleResetDepartment = () => {
    setSelectedDepartment(null);
    setDepartmentName('');
    setDepartmentColor(''); // ADD THIS LINE
    localStorage.removeItem('queueDisplayDepartmentId');
    localStorage.removeItem('queueDisplayDepartmentName');
    localStorage.removeItem('queueDisplayDepartmentColor'); // ADD THIS LINE
  };

  // Add keyboard shortcut to return to selector (Escape key)
  useEffect(() => {
    const handleKeyPress = (e) => {
      if (e.key === 'Escape' && selectedDepartment) {
        if (window.confirm('Return to department selection?')) {
          handleResetDepartment();
        }
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [selectedDepartment]);

  if (!selectedDepartment) {
    return <DepartmentSelector onSelectDepartment={handleSelectDepartment} />;
  }

  return (
    <QueueDisplay 
      departmentId={selectedDepartment} 
      departmentName={departmentName}
      departmentColor={departmentColor}
    />
  );
};

export default QueueDisplayRouter;