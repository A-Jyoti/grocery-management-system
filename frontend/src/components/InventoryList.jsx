import React from 'react';
import { Package, AlertCircle, Clock } from 'lucide-react';
import { motion } from 'framer-motion';

const InventoryList = ({ items }) => {
    const checkCritical = (item) => {
        // Check status
        if (item.status === 'Empty' || item.status === 'Low') return true;

        // Check expiry
        if (item.expiry) {
            const today = new Date();
            const expDate = new Date(item.expiry);
            // Critical if expired or expires in next 7 days
            const diffTime = expDate - today;
            const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
            if (diffDays <= 7) return true;
        }
        return false;
    };

    return (
        <div className="mt-8">
            <h2 className="text-2xl font-bold text-slate-800 mb-6 flex items-center">
                <Package className="mr-3 h-7 w-7 text-teal-600" />
                <span className="bg-clip-text text-transparent bg-gradient-to-r from-teal-700 to-emerald-600">
                    Kitchen Inventory
                </span>
                <span className="ml-3 px-3 py-1 bg-teal-100 text-teal-700 text-sm rounded-full font-medium">
                    {items.length} items
                </span>
            </h2>

            {items.length === 0 ? (
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="glass-card p-12 text-center"
                >
                    <Package className="w-16 h-16 text-slate-300 mx-auto mb-4" />
                    <p className="text-slate-500 text-lg">Your pantry is empty.</p>
                    <p className="text-slate-400">Scan items to get started!</p>
                </motion.div>
            ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                    {items.map((item, index) => {
                        const isCritical = checkCritical(item);

                        return (
                            <motion.div
                                key={item.id || index}
                                initial={{ opacity: 0, scale: 0.95 }}
                                animate={{ opacity: 1, scale: 1 }}
                                transition={{ delay: index * 0.05 }}
                                className={`glass-card overflow-hidden group border flex flex-col transition-all duration-300 ${isCritical
                                        ? 'border-red-400 bg-red-50/90 hover:shadow-red-200'
                                        : 'border-white/60 hover:shadow-lg'
                                    }`}
                            >
                                {/* Dynamic AI Image */}
                                <div className="h-40 overflow-hidden relative bg-slate-100">
                                    <img
                                        src={`https://image.pollinations.ai/prompt/grocery food item ${item.name} realistic photography high quality?width=400&height=250&nologo=true`}
                                        alt={item.name}
                                        className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-700"
                                        loading="lazy"
                                    />
                                    <div className={`absolute inset-0 opacity-60 bg-gradient-to-t ${isCritical ? 'from-red-900/60' : 'from-black/40'} to-transparent`}></div>
                                    <div className="absolute bottom-2 left-3 right-3 flex justify-between items-end text-white">
                                        <h3 className="font-bold text-lg leading-tight dropshadow-md truncate">{item.name}</h3>
                                    </div>
                                </div>

                                <div className="p-4 flex flex-col flex-1">
                                    <div className="flex justify-between items-start mb-3">
                                        <p className={`text-xs font-medium uppercase tracking-wide ${isCritical ? 'text-red-700' : 'text-slate-500'}`}>{item.brand || 'Generic'}</p>
                                        <div className={`flex-shrink-0 px-2 py-0.5 rounded-full text-[10px] font-bold border uppercase tracking-wider ${item.status === 'Low' || item.status === 'Empty'
                                                ? 'bg-red-100 text-red-700 border-red-200'
                                                : 'bg-emerald-50 text-emerald-600 border-emerald-100'
                                            }`}>
                                            {item.status || 'In Stock'}
                                        </div>
                                    </div>

                                    <div className="flex items-center justify-between mt-auto">
                                        <div>
                                            <p className={`text-[10px] uppercase tracking-widest font-semibold ${isCritical ? 'text-red-400' : 'text-slate-400'}`}>Qty</p>
                                            <p className={`font-semibold text-lg ${isCritical ? 'text-red-900' : 'text-slate-700'}`}>{item.quantity}</p>
                                        </div>

                                        {item.expiry && (
                                            <div className="text-right">
                                                <p className={`text-[10px] uppercase tracking-widest font-semibold ${isCritical ? 'text-red-400' : 'text-slate-400'}`}>Expires</p>
                                                <p className={`font-medium text-sm flex items-center justify-end gap-1 ${isCritical ? 'text-red-700' : 'text-slate-700'}`}>
                                                    <Clock className={`w-3 h-3 ${isCritical ? 'text-red-600' : 'text-teal-500'}`} /> {item.expiry}
                                                </p>
                                            </div>
                                        )}
                                    </div>

                                    {(item.status === 'Low' || isCritical) && (
                                        <div className="mt-3 pt-2 border-t border-red-200 flex items-center text-red-600 text-xs font-bold animate-pulse">
                                            <AlertCircle className="w-3 h-3 mr-1.5" />
                                            {item.status === 'Empty' ? 'Out of Stock' : 'Attention Needed'}
                                        </div>
                                    )}
                                </div>
                            </motion.div>
                        );
                    })}
                </div>
            )}
        </div>
    );
};

export default InventoryList;
