import React from 'react';
import InventoryList from '../components/InventoryList';
import ImageUpload from '../components/ImageUpload';
import { motion } from 'framer-motion';

const InventoryPage = ({ inventory, onUploadSuccess }) => {
    return (
        <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="space-y-8"
        >
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h1 className="text-3xl font-bold text-slate-800">My Inventory</h1>
                    <p className="text-slate-500">Manage your grocery items and restocking.</p>
                </div>

                {/* Upload Button could be a modal trigger, but for now lets keep the inline upload but folded or styled */}
            </div>

            <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                <h2 className="text-lg font-semibold mb-4 text-indigo-900">Add New Items</h2>
                <ImageUpload onUploadSuccess={onUploadSuccess} />
            </div>

            <InventoryList items={inventory} />
        </motion.div>
    );
};

export default InventoryPage;
