import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import Navbar from './components/Navbar';
import VoiceControl from './components/VoiceControl';
import ChatAssistant from './components/ChatAssistant';
import api from './api';

// Pages
import HomePage from './pages/HomePage';
import InventoryPage from './pages/InventoryPage';
import AlertsPage from './pages/AlertsPage';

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
  const [isChatOpen, setIsChatOpen] = useState(false);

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

  const handleUploadSuccess = (newItem) => {
    setInventory(prev => [...prev, newItem]);
  };

  const handleVoiceResponse = (history) => {
    setChatHistory(history);
    setIsChatOpen(true);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 pb-20 font-sans">
      <ScrollToTop />
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Routes>
          <Route path="/" element={<HomePage inventory={inventory} />} />
          <Route path="/inventory" element={<InventoryPage inventory={inventory} onUploadSuccess={handleUploadSuccess} />} />
          <Route path="/alerts" element={<AlertsPage />} />
        </Routes>
      </main>

      <ChatAssistant
        history={chatHistory}
        isOpen={isChatOpen}
        onClose={() => setIsChatOpen(false)}
      />

      {/* Floating Chat Toggle */}
      <div className="fixed bottom-8 right-32 z-50">
        <button
          onClick={() => setIsChatOpen(!isChatOpen)}
          className="bg-indigo-600 hover:bg-indigo-700 text-white rounded-full p-4 shadow-lg transition-transform transform hover:scale-105 flex items-center justify-center w-14 h-14"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="lucide lucide-bot"><path d="M12 8V4H8" /><rect width="16" height="12" x="4" y="8" rx="2" /><path d="M2 14h2" /><path d="M20 14h2" /><path d="M15 13v2" /><path d="M9 13v2" /></svg>
        </button>
      </div>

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
