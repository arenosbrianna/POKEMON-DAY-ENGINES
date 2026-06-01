import React from 'react';
import { Link } from 'react-router-dom';
import { BarChart3, Zap, Swords, ArrowRight } from 'lucide-react';

export default function Dashboard() {
  const engines = [
    {
      title: 'Team Engine',
      description: 'Generate optimized Gym Leader teams for Hoenn, Sinnoh, and Galar regions',
      icon: BarChart3,
      color: '#3B4CCA',
      link: '/team-engine',
      features: ['Region selection', 'Type specialization', 'Difficulty levels'],
    },
    {
      title: 'Challenger Engine',
      description: 'Select strategic challenger teams that counter Gym Leaders',
      icon: Zap,
      color: '#FFD700',
      link: '/challenger-engine',
      features: ['Aggressive strategy', 'Balanced strategy', 'Defensive strategy'],
    },
    {
      title: 'Battle Prediction',
      description: 'Predict battle outcomes with confidence scores and analysis',
      icon: Swords,
      color: '#EE1515',
      link: '/battle-prediction',
      features: ['Win probability', 'Matchup analysis', 'Team strength metrics'],
    },
  ];

  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <div className="text-center mb-12 pokemon-panel" style={{
        background: 'linear-gradient(135deg, #fff 0%, #f9f9f9 100%)',
        padding: '40px 20px'
      }}>
        <h1 className="pokemon-title" style={{ fontSize: '32px', marginBottom: '16px' }}>
          🎮 POKÉMON ENGINES 🎮
        </h1>
        <p className="pokemon-subtitle" style={{ fontSize: '12px', color: '#666' }}>
          Strategic Team Generation • Challenger Selection • Battle Prediction
        </p>
        <p className="pokemon-subtitle" style={{ fontSize: '10px', color: '#999' }}>
          For Pokémon Day II - Hoenn, Sinnoh, Galar Only
        </p>
      </div>

      {/* Engine Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {engines.map((engine) => {
          const Icon = engine.icon;
          return (
            <Link key={engine.link} to={engine.link}>
              <div
                className="pokemon-card transform hover:scale-105 transition cursor-pointer"
                style={{
                  borderColor: engine.color,
                  borderWidth: '4px'
                }}
              >
                {/* Card Header */}
                <div style={{
                  background: `linear-gradient(135deg, ${engine.color} 0%, ${engine.color}dd 100%)`,
                  padding: '20px',
                  borderBottom: '3px solid #333'
                }}>
                  <div className="flex items-center gap-3 mb-2">
                    <Icon className="text-white" size={32} />
                    <h2 className="pokemon-title" style={{ fontSize: '18px', margin: 0, color: 'white' }}>
                      {engine.title}
                    </h2>
                  </div>
                  <p style={{ color: 'white', fontSize: '11px', fontWeight: '600' }}>
                    {engine.description}
                  </p>
                </div>

                {/* Card Body */}
                <div style={{ padding: '20px' }}>
                  <p className="pokemon-subtitle">Key Features:</p>
                  <ul className="space-y-2">
                    {engine.features.map((feature) => (
                      <li key={feature} style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        fontSize: '11px',
                        fontWeight: '600',
                        color: '#333'
                      }}>
                        <span style={{
                          width: '8px',
                          height: '8px',
                          borderRadius: '50%',
                          background: engine.color
                        }} />
                        {feature}
                      </li>
                    ))}
                  </ul>

                  {/* CTA */}
                  <div style={{
                    marginTop: '16px',
                    paddingTop: '16px',
                    borderTop: '2px solid #ddd',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    fontWeight: 'bold',
                    color: engine.color,
                    fontSize: '11px'
                  }}>
                    <span>GET STARTED</span>
                    <ArrowRight size={18} />
                  </div>
                </div>
              </div>
            </Link>
          );
        })}
      </div>

      {/* Quick Start Section */}
      <div className="pokemon-panel" style={{
        background: 'linear-gradient(135deg, #fff 0%, #f9f9f9 100%)',
        borderColor: '#FFC107',
        borderWidth: '4px',
        padding: '32px'
      }}>
        <h2 className="pokemon-title" style={{ color: '#333', fontSize: '24px', marginBottom: '24px' }}>
          ⚡ QUICK START GUIDE ⚡
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
          <div style={{ display: 'flex', gap: '16px' }}>
            <div style={{
              flexShrink: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: '48px',
              height: '48px',
              borderRadius: '50%',
              background: 'linear-gradient(135deg, #FFC107 0%, #FFD700 100%)',
              border: '3px solid #333',
              fontWeight: 'bold',
              fontSize: '20px',
              color: '#333'
            }}>
              1
            </div>
            <div>
              <h3 style={{ fontSize: '12px', fontWeight: 'bold', color: '#333', marginBottom: '8px' }}>
                Generate a Team
              </h3>
              <p style={{ fontSize: '11px', color: '#666', lineHeight: '1.5' }}>
                Use the Team Engine to create a Gym Leader team with your preferred region and type specialization.
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '16px' }}>
            <div style={{
              flexShrink: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: '48px',
              height: '48px',
              borderRadius: '50%',
              background: 'linear-gradient(135deg, #FFC107 0%, #FFD700 100%)',
              border: '3px solid #333',
              fontWeight: 'bold',
              fontSize: '20px',
              color: '#333'
            }}>
              2
            </div>
            <div>
              <h3 style={{ fontSize: '12px', fontWeight: 'bold', color: '#333', marginBottom: '8px' }}>
                Select Challenger
              </h3>
              <p style={{ fontSize: '11px', color: '#666', lineHeight: '1.5' }}>
                Use the Challenger Engine to find the best counter-team with your preferred strategy.
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '16px' }}>
            <div style={{
              flexShrink: 0,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: '48px',
              height: '48px',
              borderRadius: '50%',
              background: 'linear-gradient(135deg, #FFC107 0%, #FFD700 100%)',
              border: '3px solid #333',
              fontWeight: 'bold',
              fontSize: '20px',
              color: '#333'
            }}>
              3
            </div>
            <div>
              <h3 style={{ fontSize: '12px', fontWeight: 'bold', color: '#333', marginBottom: '8px' }}>
                Predict Battle
              </h3>
              <p style={{ fontSize: '11px', color: '#666', lineHeight: '1.5' }}>
                Use the Battle Prediction Engine to see who would win and analyze the matchups.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="pokemon-panel" style={{
        background: 'linear-gradient(135deg, #fff 0%, #f9f9f9 100%)',
        borderColor: '#3B4CCA',
        borderWidth: '4px',
        padding: '32px'
      }}>
        <h2 className="pokemon-title" style={{ color: '#333', fontSize: '24px', marginBottom: '24px' }}>
          ✨ FEATURES ✨
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {[
            { title: 'Region-Specific Teams', desc: 'Generate teams for Hoenn, Sinnoh, or Galar' },
            { title: 'Type Specialization', desc: 'Choose from 17 different type specializations' },
            { title: 'Strategic Counters', desc: 'Aggressive, balanced, or defensive strategies' },
            { title: 'Battle Analysis', desc: 'Detailed matchup analysis and predictions' },
            { title: 'Machine Learning', desc: 'Powered by Random Forest and Logistic Regression' },
            { title: 'Real-time API', desc: 'Fast, responsive REST API backend' },
          ].map((feature) => (
            <div key={feature.title} style={{
              padding: '20px',
              border: '2px solid #FFC107',
              borderRadius: '8px',
              background: '#fffbf0'
            }}>
              <h3 style={{ fontSize: '12px', fontWeight: 'bold', color: '#333', marginBottom: '8px' }}>
                ✓ {feature.title}
              </h3>
              <p style={{ fontSize: '11px', color: '#666', lineHeight: '1.5' }}>
                {feature.desc}
              </p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
