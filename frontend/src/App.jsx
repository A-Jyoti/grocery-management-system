import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation, useNavigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import VoiceControl from './components/VoiceControl';
import api from './api';

// Pages
import MyKitchen from './pages/MyKitchen';
import MyManager from './pages/MyManager';
import MyFeed from './pages/MyFeed';
import Favorites from './pages/Favorites';
import BuySection from './pages/BuySection';

// Scroll to top on route change
const ScrollToTop = () => {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return null;
};

// Main App Layout
function AppContent() {
  const [inventory, setInventory] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const navigate = useNavigate();

  const fetchInventory = async () => {
    try {
      const response = await api.get('/inventory');
      setInventory(response.data);
    } catch (error) {
      console.error("Failed to fetch inventory", error);
    }
  };

  useEffect(() => {
    fetchInventory();
  }, []);

  const handleVoiceResponse = (history) => {
    setChatHistory(history);
    navigate('/manager'); // Open Manager tab on voice interaction
  };

  return (
    <div className="min-h-screen pb-20 font-sans text-slate-900 bg-transparent">
      <ScrollToTop />
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        <Routes>
          <Route path="/" element={<MyKitchen inventory={inventory} refreshInventory={fetchInventory} />} />
          <Route path="/manager" element={<MyManager chatHistory={chatHistory} />} />
          <Route path="/feed" element={<MyFeed />} />
          <Route path="/favorites" element={<Favorites />} />
          <Route path="/buy" element={<BuySection />} />
        </Routes>
      </main>

      {/* Global Voice Control */}
      <VoiceControl onResponse={handleVoiceResponse} />
    </div>
  );
}

export default function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}
