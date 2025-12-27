import React from 'react';
import { NavLink } from 'react-router-dom';
import { Home, ShoppingBag, Bell, ShoppingBasket } from 'lucide-react';

const Navbar = () => {
    const navItems = [
        { path: '/', icon: Home, label: 'Home' },
        { path: '/inventory', icon: ShoppingBag, label: 'Inventory' },
        { path: '/alerts', icon: Bell, label: 'Alerts' },
    ];

    return (
        <nav className="bg-white border-b border-slate-200 sticky top-0 z-30 shadow-sm">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-16">
                    <div className="flex items-center">
                        <div className="flex-shrink-0 flex items-center mr-8">
                            <ShoppingBasket className="h-8 w-8 text-indigo-600 mr-2" />
                            <span className="font-bold text-xl text-slate-800 tracking-tight">GroceryGenius</span>
                        </div>
                        <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
                            {navItems.map((item) => (
                                <NavLink
                                    key={item.path}
                                    to={item.path}
                                    className={({ isActive }) =>
                                        `inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium transition-all duration-200 ${isActive
                                            ? 'border-indigo-500 text-indigo-600'
                                            : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'
                                        }`
                                    }
                                >
                                    <item.icon className="h-4 w-4 mr-2" />
                                    {item.label}
                                </NavLink>
                            ))}
                        </div>
                    </div>
                </div>
            </div>
        </nav>
    );
};

export default Navbar;
