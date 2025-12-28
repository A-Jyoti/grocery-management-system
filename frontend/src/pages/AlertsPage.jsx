import React from 'react';
import Alerts from '../components/Alerts';
import { motion } from 'framer-motion';

const AlertsPage = () => {
    return (
        <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="space-y-6"
        >
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-slate-800">Alerts & Notifications</h1>
                <p className="text-slate-500">Stay on top of expiry dates and low stock.</p>
            </div>

            <Alerts />

            {/* Placeholder for more settings or future history of alerts */}
            <div className="bg-white p-8 rounded-2xl shadow-sm border border-slate-100 text-center">
                <p className="text-slate-400">All caught up! No archived alerts.</p>
            </div>
        </motion.div>
    );
};

export default AlertsPage;
