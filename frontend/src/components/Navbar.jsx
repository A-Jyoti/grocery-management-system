import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
    Refrigerator,
    ChefHat,
    Zap,
    Heart,
    ShoppingCart,
    Menu,
    X,
    LogOut
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../context/AuthContext';

const Navbar = () => {
    const location = useLocation();
    const [isOpen, setIsOpen] = useState(false);
    const { currentUser, logout } = useAuth();
    const navigate = useNavigate();

    const navItems = [
        { name: 'My Kitchen', path: '/', icon: <Refrigerator className="w-5 h-5" /> },
        { name: 'My Manager', path: '/manager', icon: <ChefHat className="w-5 h-5" /> },
        { name: 'My Feed', path: '/feed', icon: <Zap className="w-5 h-5" /> },
        { name: 'Favorites', path: '/favorites', icon: <Heart className="w-5 h-5" /> },
        { name: 'Buy', path: '/buy', icon: <ShoppingCart className="w-5 h-5" /> },
    ];

    const isActive = (path) => location.pathname === path;

    const handleLogout = async () => {
        try {
            await logout();
            navigate('/login');
        } catch (error) {
            console.error("Failed to log out", error);
        }
    };

    return (
        <nav className="fixed top-0 left-0 right-0 z-50 glass border-b border-white/40">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-20 items-center">

                    {/* Logo */}
                    <Link to="/" className="flex-shrink-0 flex items-center gap-3 group">
                        <div className="bg-gradient-to-tr from-emerald-500 to-teal-500 p-2 rounded-xl shadow-lg group-hover:scale-110 transition-transform duration-300">
                            <ChefHat className="text-white w-8 h-8" />
                        </div>
                        <span className="font-bold text-2xl tracking-tight text-slate-800">
                            Smart<span className="text-teal-600">Grocery</span>
                        </span>
                    </Link>

                    {/* Desktop Menu */}
                    <div className="hidden md:flex items-center space-x-1">
                        {currentUser ? (
                            <>
                                {navItems.map((item) => (
                                    <Link
                                        key={item.path}
                                        to={item.path}
                                        className={`relative px-4 py-3 rounded-xl flex items-center gap-2 transition-all duration-300 ${isActive(item.path)
                                            ? 'text-teal-700 font-semibold bg-teal-50/50 shadow-sm'
                                            : 'text-slate-600 hover:text-teal-600 hover:bg-white/50'
                                            }`}
                                    >
                                        {item.icon}
                                        <span>{item.name}</span>
                                        {isActive(item.path) && (
                                            <motion.div
                                                layoutId="activeTab"
                                                className="absolute bottom-0 left-0 right-0 h-1 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-full mx-4 mb-2"
                                            />
                                        )}
                                    </Link>
                                ))}
                                <button
                                    onClick={handleLogout}
                                    className="relative px-4 py-3 rounded-xl flex items-center gap-2 text-slate-600 hover:text-red-500 hover:bg-red-50 transition-all duration-300"
                                >
                                    <LogOut className="w-5 h-5" />
                                    <span>Logout</span>
                                </button>
                            </>
                        ) : (
                            <Link to="/login" className="px-6 py-2 bg-teal-500 text-white rounded-xl shadow hover:bg-teal-600 font-semibold transition-colors">
                                Log In
                            </Link>
                        )}
                    </div>

                    {/* Mobile Menu Button */}
                    <div className="md:hidden flex items-center">
                        <button
                            onClick={() => setIsOpen(!isOpen)}
                            className="p-2 rounded-lg text-slate-600 hover:bg-slate-100 transition-colors"
                        >
                            {isOpen ? <X className="w-7 h-7" /> : <Menu className="w-7 h-7" />}
                        </button>
                    </div>
                </div>
            </div>

            {/* Mobile Menu Dropdown */}
            <AnimatePresence>
                {isOpen && (
                    <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        exit={{ opacity: 0, height: 0 }}
                        className="md:hidden glass border-t border-white/40 overflow-hidden"
                    >
                        <div className="px-4 py-4 space-y-2">
                            {currentUser ? (
                                <>
                                    {navItems.map((item) => (
                                        <Link
                                            key={item.path}
                                            to={item.path}
                                            onClick={() => setIsOpen(false)}
                                            className={`flex items-center gap-3 px-4 py-4 rounded-xl text-lg font-medium transition-colors ${isActive(item.path)
                                                ? 'bg-gradient-to-r from-emerald-500/10 to-teal-500/10 text-teal-700'
                                                : 'text-slate-600 hover:bg-white/50'
                                                }`}
                                        >
                                            <div className={`${isActive(item.path) ? 'text-teal-600' : 'text-slate-400'}`}>
                                                {item.icon}
                                            </div>
                                            {item.name}
                                        </Link>
                                    ))}
                                    <button
                                        onClick={() => {
                                            handleLogout();
                                            setIsOpen(false);
                                        }}
                                        className="w-full flex items-center gap-3 px-4 py-4 rounded-xl text-lg font-medium text-red-500 hover:bg-red-50 transition-colors"
                                    >
                                        <LogOut className="text-red-500 w-5 h-5" />
                                        Logout
                                    </button>
                                </>
                            ) : (
                                <Link
                                    to="/login"
                                    onClick={() => setIsOpen(false)}
                                    className="block w-full text-center px-4 py-4 bg-teal-500 text-white rounded-xl font-bold shadow hover:bg-teal-600 transition-colors"
                                >
                                    Log In
                                </Link>
                            )}
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </nav>
    );
};

export default Navbar;
