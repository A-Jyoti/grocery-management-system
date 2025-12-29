import React, { useState, useEffect } from 'react';
import { Heart, Clock, Flame, ArrowRight } from 'lucide-react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';

const Favorites = () => {
    const [favorites, setFavorites] = useState([]);

    useEffect(() => {
        const saved = localStorage.getItem('favorites');
        if (saved) {
            setFavorites(JSON.parse(saved));
        }
    }, []);

    const removeFavorite = (id) => {
        const newFavs = favorites.filter(f => f.id !== id);
        setFavorites(newFavs);
        localStorage.setItem('favorites', JSON.stringify(newFavs));
    };

    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="pb-24 pt-6"
        >
            <h1 className="text-3xl font-bold text-slate-800 mb-6 flex items-center gap-2">
                <Heart className="text-pink-500 fill-pink-500" />
                My Favorites
            </h1>

            {favorites.length === 0 ? (
                <div className="glass-card p-12 text-center flex flex-col items-center">
                    <Heart className="w-20 h-20 text-slate-200 mb-6" />
                    <h3 className="text-xl font-semibold text-slate-700 mb-2">No favorites yet</h3>
                    <p className="text-slate-500 mb-8 max-w-md">
                        Explore the feed to find delicious recipes to add to your collection.
                    </p>
                    <Link to="/feed" className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-3 rounded-xl font-medium flex items-center gap-2 transition-all">
                        Browse Feed <ArrowRight className="w-4 h-4" />
                    </Link>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    {favorites.map((recipe, index) => (
                        <motion.div
                            key={recipe.id}
                            layout
                            initial={{ opacity: 0, scale: 0.9 }}
                            animate={{ opacity: 1, scale: 1 }}
                            exit={{ opacity: 0, scale: 0.9 }}
                            className="glass-card overflow-hidden group"
                        >
                            <div className="relative h-56 overflow-hidden">
                                <img
                                    src={recipe.image}
                                    alt={recipe.title}
                                    className="w-full h-full object-cover"
                                />
                                <div className="absolute inset-0 bg-gradient-to-t from-black/70 to-transparent" />
                                <div className="absolute bottom-4 left-4 text-white">
                                    <h3 className="text-xl font-bold">{recipe.title}</h3>
                                </div>
                                <button
                                    onClick={() => removeFavorite(recipe.id)}
                                    className="absolute top-4 right-4 bg-white/20 backdrop-blur-md p-2 rounded-full hover:bg-red-500 hover:text-white transition-all text-red-500"
                                >
                                    <Heart className="w-5 h-5 fill-current" />
                                </button>
                            </div>
                            <div className="p-4 bg-white/50 flex gap-4 text-sm text-slate-600">
                                <span className="flex items-center gap-1"><Clock className="w-4 h-4" /> {recipe.time}</span>
                                <span className="flex items-center gap-1"><Flame className="w-4 h-4 text-orange-500" /> {recipe.calories}</span>
                            </div>
                        </motion.div>
                    ))}
                </div>
            )}
        </motion.div>
    );
};

export default Favorites;
