import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate, Link } from 'react-router-dom';

export default function Login() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const { login } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            setError('');
            await login(email, password);
            navigate('/');
        } catch (err) {
            setError('Failed to log in: ' + err.message);
        }
    };

    return (
        <div className="flex items-center justify-center min-h-screen bg-slate-900 text-slate-100">
            <div className="w-full max-w-md p-8 space-y-6 bg-slate-800 rounded-xl shadow-lg border border-slate-700">
                <h2 className="text-3xl font-bold text-center text-teal-400">Welcome Back</h2>
                {error && <div className="p-3 bg-red-500/20 text-red-300 rounded text-center text-sm">{error}</div>}

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium mb-1">Email</label>
                        <input
                            type="email"
                            className="w-full px-4 py-2 bg-slate-900 border border-slate-600 rounded focus:outline-none focus:border-teal-400"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium mb-1">Password</label>
                        <input
                            type="password"
                            className="w-full px-4 py-2 bg-slate-900 border border-slate-600 rounded focus:outline-none focus:border-teal-400"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>
                    <button type="submit" className="w-full py-2 font-bold text-slate-900 bg-teal-400 rounded hover:bg-teal-300 transition-colors">
                        Log In
                    </button>
                </form>
                <div className="text-center text-sm text-slate-400">
                    Need an account? <Link to="/signup" className="text-teal-400 hover:underline">Sign Up</Link>
                </div>
            </div>
        </div>
    );
}
