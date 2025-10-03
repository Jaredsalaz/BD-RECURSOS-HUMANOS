import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import PremiumLogin from './components/PremiumLogin';
import Dashboard from './components/Dashboard';
import './App.css';

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<PremiumLogin />} />
          <Route path="/login" element={<PremiumLogin />} />
          <Route path="/dashboard" element={<Dashboard />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
