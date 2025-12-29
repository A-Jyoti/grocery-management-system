import React, { useState, useEffect } from 'react';
import { Heart, Clock, ChefHat, Flame, Loader } from 'lucide-react';
import { motion } from 'framer-motion';
import axios from 'axios';

const MyFeed = () => {
    const [recipes, setRecipes] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [selectedCategory, setSelectedCategory] = useState('All');
    const [selectedRecipe, setSelectedRecipe] = useState(null);
    const [favorites, setFavorites] = useState(() => {
        const saved = localStorage.getItem('favorites');
        return saved ? JSON.parse(saved) : [];
    });

    const CATEGORIES = ['All', 'Beef', 'Chicken', 'Dessert', 'Lamb', 'Pasta', 'Pork', 'Seafood', 'Side', 'Starter', 'Vegan', 'Vegetarian', 'Breakfast'];

    const fetchRecipes = async (term = '', category = 'All') => {
        setLoading(true);
        try {
            let url;
            if (term) {
                url = `https://www.themealdb.com/api/json/v1/1/search.php?s=${term}`;
            } else if (category && category !== 'All') {
                url = `https://www.themealdb.com/api/json/v1/1/filter.php?c=${category}`;
            } else {
                // Default initial load - maybe fetch a few varied categories or just generic search
                url = 'https://www.themealdb.com/api/json/v1/1/search.php?s=';
            }

            const response = await axios.get(url);
            let meals = response.data.meals || [];

            // If filtering by category, we only get ID, Title, Image. Need to fetch details for time/cal simulation?
            // Or just mock them for the list view.
            // For detail view, we will need to fetch by ID if we only have summary.

            const mappedRecipes = meals.map(meal => ({
                id: meal.idMeal,
                title: meal.strMeal,
                // Simulation for list view
                time: `${Math.floor(Math.random() * 40 + 20)} min`,
                calories: `${Math.floor(Math.random() * 400 + 200)} kcal`,
                image: meal.strMealThumb,
                author: meal.strArea ? `${meal.strArea} Cuisine` : 'International',
                desc: meal.strInstructions ? (meal.strInstructions.slice(0, 100) + "...") : "Delicious authentic recipe.",
                category: meal.strCategory || category,
                // Full data might be missing if from filter endpoint, so we keep what we have
                fullData: meal // Store raw data if available
            }));

            setRecipes(mappedRecipes);
        } catch (error) {
            console.error("Error fetching recipes:", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchRecipes();
    }, []);

    const handleSearch = (e) => {
        e.preventDefault();
        fetchRecipes(searchTerm, 'All');
        setSelectedCategory('All');
    };

    const handleCategoryClick = (cat) => {
        setSelectedCategory(cat);
        setSearchTerm('');
        fetchRecipes('', cat);
    };

    const openRecipe = async (recipe) => {
        // If we only have partial data (from category filter), fetch full details
        if (!recipe.fullData || !recipe.fullData.strInstructions) {
            setLoading(true);
            try {
                const res = await axios.get(`https://www.themealdb.com/api/json/v1/1/lookup.php?i=${recipe.id}`);
                if (res.data.meals && res.data.meals[0]) {
                    const meal = res.data.meals[0];
                    setSelectedRecipe({
                        ...recipe,
                        desc: meal.strInstructions,
                        fullData: meal
                    });
                }
            } catch (e) {
                console.error("Error details", e);
            } finally {
                setLoading(false);
            }
        } else {
            setSelectedRecipe(recipe);
        }
    };

    const toggleFavorite = (e, recipe) => {
        e.stopPropagation(); // Prevent opening modal
        let newFavs;
        if (favorites.some(f => f.id === recipe.id)) {
            newFavs = favorites.filter(f => f.id !== recipe.id);
        } else {
            newFavs = [...favorites, recipe];
        }
        setFavorites(newFavs);
        localStorage.setItem('favorites', JSON.stringify(newFavs));
    };

    // Helper to get ingredients list from fullData
    const getIngredients = (meal) => {
        let ingredients = [];
        for (let i = 1; i <= 20; i++) {
            const ingredient = meal[`strIngredient${i}`];
            const measure = meal[`strMeasure${i}`];
            if (ingredient && ingredient.trim() !== "") {
                ingredients.push(`${measure ? measure.trim() + " " : ""}${ingredient.trim()}`);
            }
        }
        return ingredients.filter(Boolean); // Remove any empty strings
    };

    return (
        <div className="pb-24 pt-6 min-h-screen">
            <h1 className="text-3xl font-bold text-slate-800 mb-6 flex items-center gap-2">
                <Flame className="text-orange-500 fill-orange-500" />
                Trending Recipes
            </h1>

            {/* Search and Filter */}
            <div className="mb-8 space-y-4">
                <form onSubmit={handleSearch} className="relative">
                    <input
                        type="text"
                        placeholder="Search recipes (e.g. Pasta, Beef, Cake)..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="w-full p-4 pl-12 rounded-2xl border-none shadow-sm focus:ring-2 focus:ring-teal-500 bg-white/80 backdrop-blur-sm"
                    />
                    <Loader className="absolute left-4 top-4 w-5 h-5 text-slate-400" /> {/* Just an icon placeholder actually, ideally Search icon */}
                </form>

                {/* Categories */}
                <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-none">
                    {CATEGORIES.map(cat => (
                        <button
                            key={cat}
                            onClick={() => handleCategoryClick(cat)}
                            className={`px-4 py-2 rounded-full whitespace-nowrap text-sm font-semibold transition-all ${selectedCategory === cat
                                ? 'bg-teal-600 text-white shadow-lg scale-105'
                                : 'bg-white/60 text-slate-600 hover:bg-white'
                                }`}
                        >
                            {cat}
                        </button>
                    ))}
                </div>
            </div>

            {loading && !selectedRecipe ? (
                <div className="flex justify-center items-center h-64">
                    <Loader className="w-10 h-10 text-teal-600 animate-spin" />
                </div>
            ) : recipes.length === 0 ? (
                <div className="text-center py-20 px-6 max-w-lg mx-auto">
                    <div className="bg-slate-100 rounded-full w-20 h-20 flex items-center justify-center mx-auto mb-6">
                        <ChefHat className="w-10 h-10 text-slate-400" />
                    </div>
                    <h3 className="text-xl font-bold text-slate-700 mb-2">No recipes found</h3>
                    <p className="text-slate-500 mb-6">
                        We couldn't find any recipes for "{searchTerm || selectedCategory}".
                        <br className="mb-2" />
                        <span className="text-xs mt-2 block bg-yellow-50 text-yellow-700 p-3 rounded-lg border border-yellow-100 italic">
                            Tip: Our internet database (TheMealDB) contains thousands of popular dishes,
                            but might not have very niche or "odd" items. Try broader terms like "Chicken", "Pie", or "Soup"!
                        </span>
                    </p>
                    <button
                        onClick={() => {
                            setSearchTerm('');
                            setSelectedCategory('All');
                            fetchRecipes('', 'All');
                        }}
                        className="px-6 py-2 bg-teal-600 text-white rounded-full font-semibold hover:bg-teal-700 transition-colors shadow-lg"
                    >
                        View All Recipes
                    </button>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                    {recipes.map((recipe, index) => (
                        <motion.div
                            key={recipe.id}
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: index * 0.1 }}
                            onClick={() => openRecipe(recipe)}
                            className="glass-card overflow-hidden group hover:shadow-2xl hover:-translate-y-1 transition-all duration-300 flex flex-col h-full cursor-pointer"
                        >
                            <div className="relative h-64 overflow-hidden shrink-0">
                                <img
                                    src={recipe.image}
                                    alt={recipe.title}
                                    className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
                                    loading="lazy"
                                />
                                <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent opacity-90" />
                                <div className="absolute bottom-0 left-0 p-6 text-white w-full">
                                    <span className="text-xs font-bold uppercase tracking-wider bg-orange-500/80 px-2 py-1 rounded-sm mb-2 inline-block">
                                        {recipe.category}
                                    </span>
                                    <h3 className="text-2xl font-bold mb-1 leading-tight">{recipe.title}</h3>
                                </div>
                                <button
                                    onClick={(e) => toggleFavorite(e, recipe)}
                                    className="absolute top-4 right-4 bg-white/20 backdrop-blur-md p-3 rounded-full hover:bg-white transition-colors shadow-lg group-active:scale-95"
                                >
                                    <Heart
                                        className={`w-6 h-6 transition-colors ${favorites.some(f => f.id === recipe.id) ? 'fill-red-500 text-red-500' : 'text-white'}`}
                                    />
                                </button>
                            </div>
                            <div className="p-5 flex flex-col flex-1 bg-white/40">
                                <div className="flex justify-between items-center text-slate-600">
                                    <div className="flex items-center gap-4 text-sm font-medium">
                                        <span className="flex items-center gap-1.5"><Clock className="w-4 h-4 text-teal-600" /> {recipe.time}</span>
                                        <span className="flex items-center gap-1.5"><Flame className="w-4 h-4 text-orange-500" /> {recipe.calories}</span>
                                    </div>
                                </div>
                            </div>
                        </motion.div>
                    ))}
                </div>
            )}

            {/* Recipe Modal */}
            {selectedRecipe && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm" onClick={() => setSelectedRecipe(null)}>
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="bg-white rounded-3xl w-full max-w-4xl max-h-[90vh] overflow-y-auto scrollbar-hide flex flex-col md:flex-row overflow-hidden shadow-2xl"
                        onClick={e => e.stopPropagation()}
                    >
                        {/* Image Side */}
                        <div className="w-full md:w-2/5 h-64 md:h-auto relative">
                            <img src={selectedRecipe.image} className="w-full h-full object-cover" alt="Detail" />
                            <div className="absolute inset-0 bg-black/20"></div>
                            <button onClick={() => setSelectedRecipe(null)} className="absolute top-4 left-4 bg-black/40 text-white p-2 rounded-full hover:bg-black/60 md:hidden">
                                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                            </button>
                        </div>

                        {/* Content Side */}
                        <div className="w-full md:w-3/5 p-8 bg-white overflow-y-auto">
                            <div className="flex justify-between items-start mb-6">
                                <div>
                                    <span className="text-teal-600 font-bold tracking-wide uppercase text-xs">{selectedRecipe.category}</span>
                                    <h2 className="text-3xl font-bold text-slate-800 mt-1">{selectedRecipe.title}</h2>
                                    <p className="text-slate-500 text-sm mt-1">{selectedRecipe.author}</p>
                                </div>
                                <button onClick={() => setSelectedRecipe(null)} className="hidden md:block text-slate-400 hover:text-slate-600">
                                    <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                                </button>
                            </div>

                            <div className="grid grid-cols-3 gap-4 mb-8 text-center bg-slate-50 p-4 rounded-xl">
                                <div>
                                    <p className="text-slate-400 text-xs uppercase font-bold">Time</p>
                                    <p className="text-slate-700 font-bold">{selectedRecipe.time}</p>
                                </div>
                                <div>
                                    <p className="text-slate-400 text-xs uppercase font-bold">Calories</p>
                                    <p className="text-slate-700 font-bold">{selectedRecipe.calories}</p>
                                </div>
                                <div>
                                    <p className="text-slate-400 text-xs uppercase font-bold">Yield</p>
                                    <p className="text-slate-700 font-bold">2 Servings</p>
                                </div>
                            </div>

                            <div className="mb-8">
                                <h3 className="text-lg font-bold text-slate-800 mb-3 flex items-center gap-2">
                                    <ChefHat className="w-5 h-5 text-teal-500" /> Ingredients
                                </h3>
                                <ul className="grid grid-cols-1 gap-2 text-slate-600 text-sm">
                                    {selectedRecipe.fullData && getIngredients(selectedRecipe.fullData).map((ing, i) => (
                                        <li key={i} className="flex items-center gap-2">
                                            <div className="w-1.5 h-1.5 rounded-full bg-teal-400"></div> {ing}
                                        </li>
                                    ))}
                                    {(!selectedRecipe.fullData) && <p>Loading ingredients...</p>}
                                </ul>
                            </div>

                            <div>
                                <h3 className="text-lg font-bold text-slate-800 mb-3">Instructions</h3>
                                <p className="text-slate-600 text-sm leading-relaxed whitespace-pre-line">
                                    {selectedRecipe.fullData ? selectedRecipe.fullData.strInstructions : selectedRecipe.desc}
                                </p>
                            </div>

                            {selectedRecipe.fullData && selectedRecipe.fullData.strYoutube && (
                                <a
                                    href={selectedRecipe.fullData.strYoutube}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="mt-8 block w-full text-center bg-red-600 text-white py-3 rounded-xl font-bold hover:bg-red-700 transition-colors shadow-lg shadow-red-200"
                                >
                                    Watch Video Tutorial
                                </a>
                            )}
                        </div>
                    </motion.div>
                </div>
            )}
        </div>
    );
};

export default MyFeed;
