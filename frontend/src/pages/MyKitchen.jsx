import React from 'react';
import Alerts from '../components/Alerts';
import InventoryList from '../components/InventoryList';
import { motion } from 'framer-motion';
import { Plus } from 'lucide-react';

const MyKitchen = ({ inventory }) => {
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
                        My <span className="text-transparent bg-clip-text bg-gradient-to-r from-emerald-600 to-teal-500">Kitchen</span>
                    </h1>
                    <p className="text-slate-500 mt-2 text-lg">Manage your pantry and groceries.</p>
                </div>

                <button className="bg-slate-900 hover:bg-slate-800 text-white p-3 rounded-full shadow-lg transition-transform hover:scale-105 active:scale-95 group">
                    <Plus className="w-6 h-6 group-hover:rotate-90 transition-transform duration-300" />
                </button>
            </header>

            {/* Alerts Section */}
            <Alerts />

            {/* Inventory Section */}
            <InventoryList items={inventory} />
        </motion.div>
    );
};

export default MyKitchen;
