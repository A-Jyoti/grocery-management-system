import React from 'react';
import { Package, AlertCircle } from 'lucide-react';

const InventoryList = ({ items }) => {
    return (
        <div className="mt-8">
            <h2 className="text-2xl font-bold text-slate-800 mb-4 flex items-center">
                <Package className="mr-2 h-6 w-6 text-slate-600" />
                Current Inventory
            </h2>

            {items.length === 0 ? (
                <div className="text-center py-10 bg-white rounded-xl shadow-sm border border-slate-200">
                    <p className="text-slate-500">Your pantry is empty. Upload items to get started.</p>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {items.map((item, index) => (
                        <div
                            key={item.id || index}
                            className="bg-white rounded-xl shadow-md p-5 border border-slate-100 hover:shadow-lg transition-shadow duration-300 transform hover:-translate-y-1"
                        >
                            <div className="flex justify-between items-start mb-2">
                                <h3 className="font-bold text-lg text-slate-800 line-clamp-1">{item.name}</h3>
                                <span className={`px-2 py-1 rounded-full text-xs font-semibold ${item.status === 'Low' ? 'bg-red-100 text-red-600' : 'bg-green-100 text-green-600'}`}>
                                    {item.status || 'In Stock'}
                                </span>
                            </div>
                            <p className="text-sm text-slate-500 font-medium mb-1">{item.brand}</p>
                            <div className="flex justify-between items-end mt-4">
                                <div>
                                    <p className="text-xs text-slate-400 uppercase tracking-wide">Qty</p>
                                    <p className="text-slate-700 font-medium">{item.quantity}</p>
                                </div>
                                {item.status === 'Low' && (
                                    <div className="flex items-center text-red-500 text-xs font-bold">
                                        <AlertCircle className="w-3 h-3 mr-1" />
                                        Restock Needed
                                    </div>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default InventoryList;
