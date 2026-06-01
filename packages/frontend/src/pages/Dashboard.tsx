import React from 'react';
import { Link } from 'react-router-dom';
import { BarChart3, Zap, Swords, ArrowRight } from 'lucide-react';

export default function Dashboard() {
  const engines = [
    {
      title: 'Team Engine',
      description: 'Generate optimized Gym Leader teams for Hoenn, Sinnoh, and Galar regions',
      icon: BarChart3,
      color: 'from-blue-500 to-blue-700',
      link: '/team-engine',
      features: ['Region selection', 'Type specialization', 'Difficulty levels'],
    },
    {
      title: 'Challenger Engine',
      description: 'Select strategic challenger teams that counter Gym Leaders',
      icon: Zap,
      color: 'from-yellow-500 to-orange-700',
      link: '/challenger-engine',
      features: ['Aggressive strategy', 'Balanced strategy', 'Defensive strategy'],
    },
    {
      title: 'Battle Prediction',
      description: 'Predict battle outcomes with confidence scores and analysis',
      icon: Swords,
      color: 'from-red-500 to-red-700',
      link: '/battle-prediction',
      features: ['Win probability', 'Matchup analysis', 'Team strength metrics'],
    },
  ];

  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <div className="text-center mb-12">
        <h1 className="text-5xl md:text-6xl font-bold mb-4">
          <span className="text-pokemon-primary">Pokemon</span>
          <span className="text-gray-300"> Engines</span>
        </h1>
        <p className="text-xl text-gray-300 mb-2">Strategic team generation, selection, and battle prediction</p>
        <p className="text-gray-400">For Pokemon Day II - Hoenn, Sinnoh, Galar only</p>
      </div>

      {/* Engine Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {engines.map((engine) => {
          const Icon = engine.icon;
          return (
            <Link key={engine.link} to={engine.link}>
              <div
                className={`bg-gradient-to-br ${engine.color} rounded-lg overflow-hidden shadow-lg hover:shadow-2xl transition transform hover:scale-105 h-full cursor-pointer group`}
              >
                {/* Card Header */}
                <div className="bg-black bg-opacity-30 p-6">
                  <div className="flex items-center gap-3 mb-2">
                    <Icon className="text-white" size={28} />
                    <h2 className="text-2xl font-bold text-white">{engine.title}</h2>
                  </div>
                  <p className="text-gray-100 text-sm">{engine.description}</p>
                </div>

                {/* Card Body */}
                <div className="bg-black bg-opacity-50 p-6">
                  <p className="text-gray-300 text-sm font-semibold mb-3">Key Features:</p>
                  <ul className="space-y-2">
                    {engine.features.map((feature) => (
                      <li key={feature} className="flex items-center gap-2 text-gray-200 text-sm">
                        <span className="w-1.5 h-1.5 rounded-full bg-pokemon-primary" />
                        {feature}
                      </li>
                    ))}
                  </ul>

                  {/* CTA */}
                  <div className="mt-6 pt-6 border-t border-white border-opacity-20 flex items-center gap-2 text-white font-semibold group-hover:gap-3 transition">
                    <span>Get Started</span>
                    <ArrowRight size={18} />
                  </div>
                </div>
              </div>
            </Link>
          );
        })}
      </div>

      {/* Quick Start Section */}
      <div className="bg-gray-800 rounded-lg p-8 shadow-lg">
        <h2 className="text-3xl font-bold text-pokemon-primary mb-4">Quick Start Guide</h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="flex gap-4">
            <div className="flex-shrink-0">
              <div className="flex items-center justify-center h-12 w-12 rounded-md bg-pokemon-primary text-gray-900 font-bold">
                1
              </div>
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-200 mb-1">Generate a Team</h3>
              <p className="text-gray-400 text-sm">
                Use the Team Engine to create a Gym Leader team with your preferred region and type specialization.
              </p>
            </div>
          </div>

          <div className="flex gap-4">
            <div className="flex-shrink-0">
              <div className="flex items-center justify-center h-12 w-12 rounded-md bg-pokemon-primary text-gray-900 font-bold">
                2
              </div>
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-200 mb-1">Select Challenger</h3>
              <p className="text-gray-400 text-sm">
                Use the Challenger Engine to find the best counter-team with your preferred strategy.
              </p>
            </div>
          </div>

          <div className="flex gap-4">
            <div className="flex-shrink-0">
              <div className="flex items-center justify-center h-12 w-12 rounded-md bg-pokemon-primary text-gray-900 font-bold">
                3
              </div>
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-200 mb-1">Predict Battle</h3>
              <p className="text-gray-400 text-sm">
                Use the Battle Prediction Engine to see who would win and analyze the matchups.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="bg-gray-800 rounded-lg p-8 shadow-lg">
        <h2 className="text-3xl font-bold text-pokemon-primary mb-6">Features</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-2">
            <h3 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
              <span className="text-pokemon-primary">✓</span>
              Region-Specific Teams
            </h3>
            <p className="text-gray-400 text-sm">Generate teams for Hoenn, Sinnoh, or Galar</p>
          </div>

          <div className="space-y-2">
            <h3 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
              <span className="text-pokemon-primary">✓</span>
              Type Specialization
            </h3>
            <p className="text-gray-400 text-sm">Choose from 17 different type specializations</p>
          </div>

          <div className="space-y-2">
            <h3 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
              <span className="text-pokemon-primary">✓</span>
              Strategic Counters
            </h3>
            <p className="text-gray-400 text-sm">Aggressive, balanced, or defensive strategies</p>
          </div>

          <div className="space-y-2">
            <h3 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
              <span className="text-pokemon-primary">✓</span>
              Battle Analysis
            </h3>
            <p className="text-gray-400 text-sm">Detailed matchup analysis and predictions</p>
          </div>

          <div className="space-y-2">
            <h3 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
              <span className="text-pokemon-primary">✓</span>
              Machine Learning
            </h3>
            <p className="text-gray-400 text-sm">Powered by Random Forest and Logistic Regression</p>
          </div>

          <div className="space-y-2">
            <h3 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
              <span className="text-pokemon-primary">✓</span>
              Real-time API
            </h3>
            <p className="text-gray-400 text-sm">Fast, responsive REST API backend</p>
          </div>
        </div>
      </div>
    </div>
  );
}
