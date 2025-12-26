import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import ImageUpload from './components/ImageUpload';
import InventoryList from './components/InventoryList';
import VoiceControl from './components/VoiceControl';
import Alerts from './components/Alerts';
import api from './api';

function App() {
  const [inventory, setInventory] = useState([]);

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

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 pb-20">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Dashboard Alerts */}
          <div className="lg:col-span-3">
            <Alerts />
          </div>

          {/* Left Column: Actions */}
          <div className="lg:col-span-1 space-y-6">
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
              <h2 className="text-xl font-bold text-slate-800 mb-2">Add Items</h2>
              <p className="text-slate-500 mb-4">Upload packet images to automatically track inventory.</p>
              <ImageUpload onUploadSuccess={handleUploadSuccess} />
            </div>

            <div className="bg-indigo-50 p-6 rounded-2xl border border-indigo-100">
              <h2 className="text-xl font-bold text-indigo-900 mb-2">Voice Assistant</h2>
              <p className="text-indigo-700 mb-4">Try saying:</p>
              <ul className="list-disc list-inside text-indigo-600 space-y-1">
                <li>"Suggest a recipe with my ingredients"</li>
                <li>"Order low stock items"</li>
              </ul>
            </div>
          </div>

          {/* Right Column: Inventory */}
          <div className="lg:col-span-2">
            <InventoryList items={inventory} />
          </div>
        </div>
      </main>

      <VoiceControl />
    </div>
  );
}

export default App;
