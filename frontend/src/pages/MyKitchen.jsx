import React, { useState } from 'react';
import Alerts from '../components/Alerts';
import InventoryList from '../components/InventoryList';
import { motion } from 'framer-motion';
import { Plus, X } from 'lucide-react';
import ImageUpload from '../components/ImageUpload';

import { useAuth } from '../context/AuthContext';

const MyKitchen = ({ inventory, refreshInventory }) => {
    const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
    const { currentUser } = useAuth();

    const username = currentUser?.displayName || currentUser?.email?.split('@')[0] || "My";
    const titleText = username.charAt(0).toUpperCase() + username.slice(1);

    const handleUploadSuccess = (data) => {
        setIsUploadModalOpen(false);
        if (refreshInventory) refreshInventory();
    };

    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="pb-24 pt-6"
        >
            <header className="mb-8 flex justify-between items-end px-2">
                <div>
                    <h1 className="text-4xl font-bold text-slate-900 tracking-tight">
                        {titleText}'s <span className="text-transparent bg-clip-text bg-gradient-to-r from-emerald-600 to-teal-500">Kitchen</span>
                    </h1>
                    <p className="text-slate-500 mt-2 text-lg">Manage your pantry and groceries.</p>
                </div>

                <button
                    onClick={() => setIsUploadModalOpen(true)}
                    className="bg-slate-900 hover:bg-slate-800 text-white p-3 rounded-full shadow-lg transition-transform hover:scale-105 active:scale-95 group"
                >
                    <Plus className="w-6 h-6 group-hover:rotate-90 transition-transform duration-300" />
                </button>
            </header>

            {/* Alerts Section */}
            <Alerts />

            {/* Inventory Section */}
            <InventoryList items={inventory} />

            {/* Upload Modal */}
            {isUploadModalOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.95 }}
                        className="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden"
                    >
                        <div className="flex justify-between items-center p-4 border-b border-slate-100">
                            <h3 className="text-lg font-semibold text-slate-800">Add New Item</h3>
                            <button
                                onClick={() => setIsUploadModalOpen(false)}
                                className="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-50 rounded-full transition"
                            >
                                <X className="w-5 h-5" />
                            </button>
                        </div>

                        <div className="p-4">
                            <ImageUpload onUploadSuccess={handleUploadSuccess} />
                        </div>
                    </motion.div>
                </div>
            )}
        </motion.div>
    );
};

export default MyKitchen;
