import React, { useEffect, useState } from 'react';
import { AlertTriangle, PackageX, ShoppingCart } from 'lucide-react';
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

    if (loading) return null; // Or a subtle spinner

    const hasAlerts = alerts.expiring_soon.length > 0 || alerts.empty_items.length > 0 || alerts.low_stock.length > 0;

    if (!hasAlerts) return null;

    return (
        <div className="mb-8 space-y-4">
            {/* Expiry Alerts */}
            {alerts.expiring_soon.length > 0 && (
                <div className="bg-orange-50 border border-orange-200 rounded-xl p-4 flex items-start space-x-3">
                    <div className="p-2 bg-orange-100 rounded-full shrink-0">
                        <AlertTriangle className="w-5 h-5 text-orange-600" />
                    </div>
                    <div>
                        <h3 className="text-orange-900 font-semibold">Expiring Soon</h3>
                        <p className="text-orange-700 text-sm mt-1">
                            {alerts.expiring_soon.length} items are expiring within 10 days: {' '}
                            <span className="font-medium">
                                {alerts.expiring_soon.map(item => item.name).join(', ')}
                            </span>
                        </p>
                    </div>
                </div>
            )}

            {/* Empty Items Alerts */}
            {alerts.empty_items.length > 0 && (
                <div className="bg-red-50 border border-red-200 rounded-xl p-4 flex items-start space-x-3">
                    <div className="p-2 bg-red-100 rounded-full shrink-0">
                        <PackageX className="w-5 h-5 text-red-600" />
                    </div>
                    <div>
                        <h3 className="text-red-900 font-semibold">Out of Stock</h3>
                        <p className="text-red-700 text-sm mt-1">
                            {alerts.empty_items.length} items are empty. Time to restock: {' '}
                            <span className="font-medium">
                                {alerts.empty_items.map(item => item.name).join(', ')}
                            </span>
                        </p>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Alerts;
