import React from 'react';
import { ShoppingBasket } from 'lucide-react';

const Navbar = () => {
    return (
        <nav className="bg-slate-900 text-white shadow-lg">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-16">
                    <div className="flex items-center">
                        <ShoppingBasket className="h-8 w-8 text-green-400" />
                        <span className="ml-2 text-xl font-bold tracking-wider">SmartGrocery</span>
                    </div>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
