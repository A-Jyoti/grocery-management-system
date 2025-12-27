import React from 'react';
import { Link } from 'react-router-dom';
import { ShoppingBasket, AlertTriangle, Mic, Camera, ArrowRight, ChefHat } from 'lucide-react';
import { motion } from 'framer-motion';

const HomePage = ({ inventory = [] }) => {
    const lowStockCount = inventory.filter(i => i.status === 'Low').length;
    const expiringCount = inventory.filter(i => {
        // Basic check if "Expiring Soon" logical check was needed, 
        // but for now relying on backend or simple alert check
        // Let's just count total items for now to keep it simple and safe
        return false;
    }).length;

    return (
        <div className="space-y-8">
            {/* Hero Section */}
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-gradient-to-r from-indigo-600 to-purple-600 rounded-3xl p-8 text-white shadow-xl relative overflow-hidden"
            >
                <div className="relative z-10">
                    <h1 className="text-4xl font-bold mb-2">Welcome Back!</h1>
                    <p className="text-indigo-100 text-lg max-w-xl">
                        Your kitchen is fully stocked and ready. You have {inventory.length} items to choose from.
                    </p>

                    <div className="mt-8 flex gap-4">
                        <Link to="/inventory" className="bg-white text-indigo-600 px-6 py-3 rounded-full font-semibold shadow-md hover:bg-indigo-50 transition flex items-center">
                            View Inventory <ArrowRight className="ml-2 h-4 w-4" />
                        </Link>
                    </div>
                </div>

                {/* Decorative Background Elements */}
                <div className="absolute right-0 top-0 h-full w-1/3 opacity-10 bg-white transform -skew-x-12 translate-x-10"></div>
                <ChefHat className="absolute right-10 bottom-10 h-32 w-32 text-indigo-400 opacity-20" />
            </motion.div>

            {/* Quick Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <motion.div
                    whileHover={{ scale: 1.02 }}
                    className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 flex items-center justify-between"
                >
                    <div>
                        <p className="text-slate-500 text-sm font-medium">Total Items</p>
                        <h3 className="text-3xl font-bold text-slate-800">{inventory.length}</h3>
                    </div>
                    <div className="bg-blue-50 p-3 rounded-full">
                        <ShoppingBasket className="h-6 w-6 text-blue-600" />
                    </div>
                </motion.div>

                <motion.div
                    whileHover={{ scale: 1.02 }}
                    className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 flex items-center justify-between"
                >
                    <div>
                        <p className="text-slate-500 text-sm font-medium">Low Stock</p>
                        <h3 className="text-3xl font-bold text-slate-800">{lowStockCount}</h3>
                    </div>
                    <div className="bg-orange-50 p-3 rounded-full">
                        <AlertTriangle className="h-6 w-6 text-orange-600" />
                    </div>
                </motion.div>

                <motion.div
                    whileHover={{ scale: 1.02 }}
                    className="bg-gradient-to-br from- emerald-500 to-teal-600 p-6 rounded-2xl shadow-md text-white flex flex-col justify-center items-center cursor-pointer text-center"
                >
                    <Mic className="h-8 w-8 mb-2" />
                    <p className="font-semibold">Voice Command</p>
                    <span className="text-xs opacity-80 mt-1">"Restock pasta"</span>
                </motion.div>
            </div>

            {/* Recent Activity / Hints */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                    <h3 className="text-lg font-bold text-slate-800 mb-4 flex items-center">
                        <Camera className="h-5 w-5 mr-2 text-indigo-500" />
                        Quick Actions
                    </h3>
                    <div className="space-y-3">
                        <div className="flex items-center p-3 bg-slate-50 rounded-xl hover:bg-slate-100 transition cursor-pointer">
                            <div className="h-10 w-10 bg-white rounded-full flex items-center justify-center shadow-sm mr-4 text-2xl">📸</div>
                            <div>
                                <p className="font-medium text-slate-700">Scan Groceries</p>
                                <p className="text-xs text-slate-500">Upload an image to add items</p>
                            </div>
                        </div>
                        <div className="flex items-center p-3 bg-slate-50 rounded-xl hover:bg-slate-100 transition cursor-pointer">
                            <div className="h-10 w-10 bg-white rounded-full flex items-center justify-center shadow-sm mr-4 text-2xl">🍲</div>
                            <div>
                                <p className="font-medium text-slate-700">Get Recipe Ideas</p>
                                <p className="text-xs text-slate-500">Based on what you have</p>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="bg-gradient-to-br from-slate-900 to-slate-800 p-6 rounded-2xl shadow-md text-white">
                    <h3 className="text-lg font-bold mb-4">Did you know?</h3>
                    <p className="text-slate-300 mb-4">
                        You can tell the assistant how you are feeling, and it will suggest recipes to match your mood!
                    </p>
                    <div className="bg-white/10 p-4 rounded-xl backdrop-blur-sm">
                        <p className="italic text-sm">"I'm feeling a bit under the weather, suggest something warm."</p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default HomePage;
