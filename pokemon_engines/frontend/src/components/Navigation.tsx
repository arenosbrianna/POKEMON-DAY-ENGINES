import React from 'react';
import { Link } from 'react-router-dom';
import { BarChart3, Zap, Swords, Home } from 'lucide-react';

export default function Navigation() {
  return (
    <nav className="bg-gradient-to-r from-pokemon-secondary to-pokemon-primary shadow-lg sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2 font-bold text-xl text-gray-900 hover:text-gray-700 transition">
            <span className="text-2xl">⚡</span>
            <span>Pokemon Engines</span>
          </Link>

          {/* Navigation Links */}
          <div className="flex items-center space-x-1">
            <Link
              to="/"
              className="flex items-center space-x-1 px-3 py-2 rounded-md text-gray-900 hover:bg-black hover:bg-opacity-10 transition"
              title="Dashboard"
            >
              <Home size={18} />
              <span className="hidden sm:inline">Home</span>
            </Link>

            <Link
              to="/team-engine"
              className="flex items-center space-x-1 px-3 py-2 rounded-md text-gray-900 hover:bg-black hover:bg-opacity-10 transition"
              title="Team Engine"
            >
              <BarChart3 size={18} />
              <span className="hidden sm:inline">Team</span>
            </Link>

            <Link
              to="/challenger-engine"
              className="flex items-center space-x-1 px-3 py-2 rounded-md text-gray-900 hover:bg-black hover:bg-opacity-10 transition"
              title="Challenger Engine"
            >
              <Zap size={18} />
              <span className="hidden sm:inline">Challenger</span>
            </Link>

            <Link
              to="/battle-prediction"
              className="flex items-center space-x-1 px-3 py-2 rounded-md text-gray-900 hover:bg-black hover:bg-opacity-10 transition"
              title="Battle Prediction"
            >
              <Swords size={18} />
              <span className="hidden sm:inline">Battle</span>
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}
