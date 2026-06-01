import React from 'react';
import { Link } from 'react-router-dom';
import { BarChart3, Zap, Swords, Home } from 'lucide-react';

export default function Navigation() {
  return (
    <nav className="sticky top-0 z-50 shadow-lg" style={{
      background: '#EE1515',
      borderBottom: '6px solid #333'
    }}>
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-20">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-3 font-bold text-2xl text-white hover:text-gray-200 transition transform hover:scale-110">
            <span className="text-4xl animate-bounce-pokemon" style={{ textShadow: '2px 2px 0 #333' }}>⚡</span>
            <span style={{
              textShadow: '3px 3px 0 #333, 6px 6px 0 rgba(0,0,0,0.2)',
              fontWeight: 'bold',
              letterSpacing: '2px',
              fontFamily: "'Press Start 2P', Arial, sans-serif",
              fontSize: '14px',
              color: '#fff'
            }}>POKÉDEX</span>
          </Link>

          {/* Navigation Links */}
          <div className="flex items-center space-x-2">
            <Link
              to="/"
              className="pokemon-button flex items-center space-x-1 px-4 py-2"
              title="Dashboard"
            >
              <Home size={18} />
              <span className="hidden sm:inline">Home</span>
            </Link>

            <Link
              to="/team-engine"
              className="pokemon-button flex items-center space-x-1 px-4 py-2"
              title="Team Engine"
            >
              <BarChart3 size={18} />
              <span className="hidden sm:inline">Team</span>
            </Link>

            <Link
              to="/challenger-engine"
              className="pokemon-button flex items-center space-x-1 px-4 py-2"
              title="Challenger Engine"
            >
              <Zap size={18} />
              <span className="hidden sm:inline">Challenger</span>
            </Link>

            <Link
              to="/battle-prediction"
              className="pokemon-button flex items-center space-x-1 px-4 py-2"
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
