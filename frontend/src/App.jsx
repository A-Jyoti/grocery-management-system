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

import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Signup from './pages/Signup';

import { useAuth } from './context/AuthContext';

// Main App Layout
function AppContent() {
  const [inventory, setInventory] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const navigate = useNavigate();
  const { currentUser } = useAuth();

  const fetchInventory = async () => {
    if (!currentUser) return;
    try {
      const response = await api.get('/inventory');
      setInventory(response.data);
    } catch (error) {
      console.error("Failed to fetch inventory", error);
    }
  };

  useEffect(() => {
    fetchInventory();
  }, [currentUser]);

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
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />

          <Route path="/" element={
            <ProtectedRoute>
              <MyKitchen inventory={inventory} refreshInventory={fetchInventory} />
            </ProtectedRoute>
          } />
          <Route path="/manager" element={
            <ProtectedRoute>
              <MyManager chatHistory={chatHistory} />
            </ProtectedRoute>
          } />
          <Route path="/feed" element={
            <ProtectedRoute>
              <MyFeed />
            </ProtectedRoute>
          } />
          <Route path="/favorites" element={
            <ProtectedRoute>
              <Favorites />
            </ProtectedRoute>
          } />
          <Route path="/buy" element={
            <ProtectedRoute>
              <BuySection />
            </ProtectedRoute>
          } />
        </Routes>
      </main>

      {/* Global Voice Control, only show if authenticated? */}
      {/* ProtectedRoute doesn't wrap this, but we should probably hide it if not logged in.
          Navbar handles it? Layout refactoring might be better but for now: */}
      <Routes>
        <Route path="*" element={
          <ProtectedRoute>
            <VoiceControl onResponse={handleVoiceResponse} />
          </ProtectedRoute>
        } />
        <Route path="/login" element={null} />
        <Route path="/signup" element={null} />
      </Routes>
    </div>
  );
}

export default function App() {
  return (
    <Router>
      <AuthProvider>
        <AppContent />
      </AuthProvider>
    </Router>
  );
}
