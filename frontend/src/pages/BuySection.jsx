import React, { useState, useEffect } from 'react';
import { ShoppingCart, Truck, CheckCircle } from 'lucide-react';
import { motion } from 'framer-motion';
import api from '../api';

const MOCK_ORDERS = [
    { id: '#ORD-9281', date: 'Today, 10:30 AM', status: 'On the way', items: 'Milk, Eggs, Bread', total: '$15.90' },
    { id: '#ORD-8821', date: 'Dec 25, 2024', status: 'Delivered', items: 'Pasta, Tomato Sauce', total: '$12.50' },
    { id: '#ORD-7732', date: 'Dec 20, 2024', status: 'Delivered', items: 'Chicken Breast, Rice', total: '$24.00' },
];

const BuySection = () => {
    const [restockItems, setRestockItems] = useState([]);

    useEffect(() => {
        const fetchRestock = async () => {
            try {
                const response = await api.get('/alerts');
                // Combine empty and low stock
                setRestockItems([...response.data.empty_items, ...response.data.low_stock]);
            } catch (error) {
                console.error("Failed to fetch restock items", error);
            }
        };
        fetchRestock();
    }, []);

    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="pb-24 pt-6"
        >
            <h1 className="text-3xl font-bold text-slate-800 mb-8 flex items-center gap-2">
                <ShoppingCart className="text-indigo-600" />
                Buy & Orders
            </h1>

            {/* Restock Section */}
            <div className="mb-10">
                <h2 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2">
                    <span className="w-2 h-8 bg-orange-500 rounded-full"></span>
                    Restock Needed
                </h2>
                {restockItems.length === 0 ? (
                    <div className="glass-card p-6 text-center text-slate-500 italic">
                        All stocked up! Nothing urgent to buy.
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        {restockItems.map((item, idx) => (
                            <div key={idx} className="glass-card p-5 flex justify-between items-center group hover:border-orange-200 transition-colors">
                                <div>
                                    <h3 className="font-bold text-slate-800">{item.name}</h3>
                                    <p className="text-xs text-orange-600 font-semibold bg-orange-50 inline-block px-2 py-1 rounded-md mt-1 border border-orange-100">
                                        {item.status || 'Low Stock'}
                                    </p>
                                </div>
                                <button className="bg-slate-900 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-orange-600 transition-colors">
                                    Add to Cart
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Orders Section */}
            <div>
                <h2 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2">
                    <span className="w-2 h-8 bg-blue-500 rounded-full"></span>
                    Recent Orders
                </h2>
                <div className="space-y-4">
                    {MOCK_ORDERS.map((order) => (
                        <div key={order.id} className="glass-card p-6 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                            <div className="flex items-start gap-4">
                                <div className={`p-3 rounded-full shrink-0 ${order.status === 'Delivered' ? 'bg-green-100 text-green-600' : 'bg-blue-100 text-blue-600'}`}>
                                    {order.status === 'Delivered' ? <CheckCircle className="w-6 h-6" /> : <Truck className="w-6 h-6" />}
                                </div>
                                <div>
                                    <div className="flex items-center gap-2">
                                        <h3 className="font-bold text-slate-800 text-lg">{order.id}</h3>
                                        <span className="text-xs text-slate-400 font-medium">| {order.date}</span>
                                    </div>
                                    <p className="text-slate-600 mt-1">{order.items}</p>
                                    <p className="font-bold text-slate-900 mt-2">{order.total}</p>
                                </div>
                            </div>
                            <div className="flex-shrink-0 self-end md:self-center">
                                <span className={`px-3 py-1 rounded-full text-sm font-bold border ${order.status === 'Delivered'
                                    ? 'bg-green-50 text-green-700 border-green-200'
                                    : 'bg-blue-50 text-blue-700 border-blue-200 animate-pulse'
                                    }`}>
                                    {order.status}
                                </span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </motion.div>
    );
};

export default BuySection;
