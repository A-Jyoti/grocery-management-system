import React, { useEffect, useState } from 'react';
import { AlertTriangle, PackageX, Clock } from 'lucide-react';
import { motion } from 'framer-motion';
import api from '../api';

const Alerts = () => {
    const [alerts, setAlerts] = useState({ expiring_soon: [], empty_items: [], low_stock: [] });
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchAlerts = async () => {
            try {
                const response = await api.get('/alerts');
                setAlerts(response.data);
            } catch (error) {
                console.error("Failed to fetch alerts", error);
            } finally {
                setLoading(false);
            }
        };

        fetchAlerts();
    }, []);

    if (loading) return null;

    const hasAlerts = alerts.expiring_soon.length > 0 || alerts.empty_items.length > 0;

    if (!hasAlerts) return null;

    return (
        <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8 space-y-4"
        >
            {/* Expiring Alerts */}
            {alerts.expiring_soon.length > 0 && (
                <div className="glass-card bg-orange-50/50 border-orange-100 p-5 flex items-start space-x-4 relative overflow-hidden">
                    <div className="absolute top-0 right-0 -mr-4 -mt-4 w-24 h-24 bg-orange-200/30 rounded-full blur-2xl"></div>
                    <div className="p-3 bg-gradient-to-br from-orange-400 to-red-500 rounded-xl shadow-lg shrink-0 z-10">
                        <Clock className="w-6 h-6 text-white" />
                    </div>
                    <div className="z-10">
                        <h3 className="text-slate-800 font-bold text-lg">Expiring Soon</h3>
                        <p className="text-slate-600 text-sm mt-1 mb-2">
                            {alerts.expiring_soon.length} items need to be used within 10 days.
                        </p>
                        <div className="flex flex-wrap gap-2">
                            {alerts.expiring_soon.map((item, idx) => (
                                <span key={idx} className="bg-white/60 px-2 py-1 rounded-md text-orange-700 text-xs font-semibold border border-orange-100">
                                    {item.name}
                                </span>
                            ))}
                        </div>
                    </div>
                </div>
            )}

            {/* Empty Items Alerts */}
            {alerts.empty_items.length > 0 && (
                <div className="glass-card bg-red-50/50 border-red-100 p-5 flex items-start space-x-4 relative overflow-hidden">
                    <div className="absolute top-0 right-0 -mr-4 -mt-4 w-24 h-24 bg-red-200/30 rounded-full blur-2xl"></div>
                    <div className="p-3 bg-gradient-to-br from-red-500 to-pink-600 rounded-xl shadow-lg shrink-0 z-10">
                        <PackageX className="w-6 h-6 text-white" />
                    </div>
                    <div className="z-10">
                        <h3 className="text-slate-800 font-bold text-lg">Out of Stock</h3>
                        <p className="text-slate-600 text-sm mt-1 mb-2">
                            {alerts.empty_items.length} items are completely empty.
                        </p>
                        <div className="flex flex-wrap gap-2">
                            {alerts.empty_items.map((item, idx) => (
                                <span key={idx} className="bg-white/60 px-2 py-1 rounded-md text-red-700 text-xs font-semibold border border-red-100">
                                    {item.name}
                                </span>
                            ))}
                        </div>
                    </div>
                </div>
            )}
        </motion.div>
    );
};

export default Alerts;
