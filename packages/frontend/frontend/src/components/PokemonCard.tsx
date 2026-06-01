import React, { useState } from 'react';
import clsx from 'clsx';
import { Pokemon } from '@/types';

interface PokemonCardProps {
  pokemon: Pokemon;
  onClick?: () => void;
  selected?: boolean;
  compact?: boolean;
  showTooltip?: boolean;
}

const typeColors: Record<string, string> = {
  fire: 'bg-red-500',
  water: 'bg-blue-500',
  grass: 'bg-green-500',
  electric: 'bg-yellow-500',
  ice: 'bg-cyan-500',
  fighting: 'bg-orange-700',
  poison: 'bg-purple-500',
  ground: 'bg-yellow-600',
  flying: 'bg-blue-400',
  psychic: 'bg-pink-500',
  bug: 'bg-green-600',
  rock: 'bg-gray-500',
  ghost: 'bg-purple-700',
  dragon: 'bg-blue-700',
  dark: 'bg-gray-700',
  steel: 'bg-gray-400',
  fairy: 'bg-pink-400',
};

/**
 * PokemonCard - Displays comprehensive Pokémon information
 * 
 * Shows:
 * - Pokémon name and National Pokedex ID
 * - Types (with color coding)
 * - Native region (where Pokémon first appears)
 * - All 6 base stats: HP, Attack, Defense, Sp.Atk, Sp.Def, Speed
 * - Optional image
 * 
 * Data Structure:
 * - Native region determined from Pokemon ID and generation mapping
 * - All stats sourced from PokéAPI base stats
 * - Types extracted from PokéAPI type information
 */
export default function PokemonCard({ pokemon, onClick, selected = false, compact = false, showTooltip = false }: PokemonCardProps) {
  const [expandedStats, setExpandedStats] = useState(false);
  const [isHovering, setIsHovering] = useState(false);
  const [tooltipVisible, setTooltipVisible] = useState(false);
  
  // Handle both 'type' and 'types' field names
  const pokemonTypes = pokemon.types || pokemon.type || [];
  
  // Format native region for display
  const displayRegion = pokemon.native_region 
    ? pokemon.native_region.charAt(0).toUpperCase() + pokemon.native_region.slice(1)
    : 'Unknown';

  return (
    <div
      onClick={onClick}
      onMouseEnter={() => {
        setIsHovering(true);
        if (showTooltip) setTooltipVisible(true);
      }}
      onMouseLeave={() => {
        setIsHovering(false);
        if (!compact && !showTooltip) setExpandedStats(false);
        if (showTooltip) setTooltipVisible(false);
      }}
      className={clsx(
        'pokedex-card rounded-lg cursor-pointer transition transform relative',
        compact ? 'p-2 h-48 flex flex-col' : 'p-3 aspect-square flex flex-col',
        selected
          ? 'ring-4 ring-yellow-400 shadow-2xl scale-105'
          : 'hover:shadow-xl'
      )}
    >
      {/* Image Container - Pokédex Style */}
      {pokemon.imageUrl && (
        <div className={clsx(
          'bg-gradient-to-b from-blue-100 to-blue-50 rounded-lg flex items-center justify-center border-4 border-blue-300 shadow-inner',
          compact ? 'mb-1 p-1 flex-shrink-0' : 'mb-2 p-1 flex-shrink-0'
        )} style={{
          minHeight: compact ? '60px' : '80px',
          background: 'linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%)'
        }}>
          <img 
            src={pokemon.imageUrl} 
            alt={pokemon.name} 
            className={clsx(
              'object-contain drop-shadow-lg hover:scale-110 transition-transform',
              compact ? 'h-12 w-12' : 'h-14 w-14'
            )}
            onError={(e) => {
              e.currentTarget.style.display = 'none';
            }}
          />
        </div>
      )}

      {/* Header: Name and ID */}
      <div className={clsx('flex justify-between items-start', compact ? 'mb-1' : 'mb-2')}>
        <h3 className={clsx('capitalize truncate flex-1 font-bold', compact ? 'text-xs text-gray-800' : 'text-sm text-gray-800')}>
          {pokemon.name}
        </h3>
        <span className={clsx('ml-2 whitespace-nowrap font-bold', compact ? 'text-xs text-gray-700' : 'text-xs text-gray-700')}>{compact ? `#${pokemon.id}` : `#${pokemon.id}`}</span>
      </div>

      {/* Native Region Badge */}
      {pokemon.native_region && !compact && (
        <div className="text-xs bg-gradient-to-r from-blue-500 to-blue-600 text-white px-3 py-1 rounded-full inline-block mb-3 font-bold shadow-md">
          🗺️ {displayRegion}
        </div>
      )}

      {/* Types */}
      <div className={clsx('flex flex-wrap gap-1', compact ? 'mb-1' : 'mb-2')}>
        {pokemonTypes.map((t) => (
          <span
            key={t}
            className={clsx(
              'type-badge capitalize text-white font-bold',
              compact ? 'text-xs px-1 py-0.5' : 'text-xs px-1 py-0.5',
              `type-${t.toLowerCase()}`
            )}
          >
            {t}
          </span>
        ))}
      </div>

      {/* Stats Section */}
      {pokemon.stats && !showTooltip && (
        <div className={clsx(
          'text-xs text-gray-700 space-y-2 border-t-4 border-gray-300 pt-4',
          compact && !isHovering ? 'hidden' : 'block'
        )}>
          {/* Core Stats (always shown in non-compact mode) */}
          {!compact && (
            <>
              <div className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="font-bold">HP</span>
                  <div className="stat-bar flex-1 mx-2">
                    <div className="stat-bar-fill" style={{ width: `${Math.min(pokemon.stats.hp / 1.5, 100)}%` }}>
                      {pokemon.stats.hp}
                    </div>
                  </div>
                </div>
                <div className="flex justify-between items-center">
                  <span className="font-bold">ATK</span>
                  <div className="stat-bar flex-1 mx-2">
                    <div className="stat-bar-fill" style={{ width: `${Math.min(pokemon.stats.attack / 1.5, 100)}%` }}>
                      {pokemon.stats.attack}
                    </div>
                  </div>
                </div>
                <div className="flex justify-between items-center">
                  <span className="font-bold">DEF</span>
                  <div className="stat-bar flex-1 mx-2">
                    <div className="stat-bar-fill" style={{ width: `${Math.min(pokemon.stats.defense / 1.5, 100)}%` }}>
                      {pokemon.stats.defense}
                    </div>
                  </div>
                </div>
              </div>

              {/* Expandable Button for Full Stats */}
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  setExpandedStats(!expandedStats);
                }}
                className="pokedex-button w-full mt-3 py-2 px-3 text-xs"
              >
                {expandedStats ? '▼ Hide Stats' : '▶ Show Stats'}
              </button>
            </>
          )}

          {/* Extended Stats (shown when expanded in non-compact or hovering in compact) */}
          {((expandedStats && !compact) || (compact && isHovering) || (!compact && isHovering)) && (
            <div className="space-y-2 mt-3 pt-3 border-t-2 border-gray-300 animate-slideDown">
              <div className="flex justify-between items-center">
                <span className="font-bold">Sp.Atk</span>
                <div className="stat-bar flex-1 mx-2">
                  <div className="stat-bar-fill" style={{ width: `${Math.min(pokemon.stats.sp_atk / 1.5, 100)}%` }}>
                    {pokemon.stats.sp_atk}
                  </div>
                </div>
              </div>
              <div className="flex justify-between items-center">
                <span className="font-bold">Sp.Def</span>
                <div className="stat-bar flex-1 mx-2">
                  <div className="stat-bar-fill" style={{ width: `${Math.min(pokemon.stats.sp_def / 1.5, 100)}%` }}>
                    {pokemon.stats.sp_def}
                  </div>
                </div>
              </div>
              <div className="flex justify-between items-center">
                <span className="font-bold">Speed</span>
                <div className="stat-bar flex-1 mx-2">
                  <div className="stat-bar-fill" style={{ width: `${Math.min(pokemon.stats.speed / 1.5, 100)}%` }}>
                    {pokemon.stats.speed}
                  </div>
                </div>
              </div>
              
              {/* Additional Info */}
              {pokemon.height && (
                <div className="flex justify-between text-gray-600 text-xs mt-2">
                  <span className="font-bold">Height:</span>
                  <span>{pokemon.height}m</span>
                </div>
              )}
              {pokemon.weight && (
                <div className="flex justify-between text-gray-600 text-xs">
                  <span className="font-bold">Weight:</span>
                  <span>{pokemon.weight}kg</span>
                </div>
              )}
              {pokemon.abilities && pokemon.abilities.length > 0 && (
                <div className="flex flex-col text-gray-600 text-xs gap-1 mt-2">
                  <span className="font-bold">Abilities:</span>
                  <div className="text-gray-700 ml-2">
                    {pokemon.abilities.map(a => (
                      <div key={a} className="text-xs">• {a}</div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Tooltip Popup (for Battle Prediction) */}
      {showTooltip && tooltipVisible && pokemon.stats && (
        <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 bg-gray-900 text-white rounded-lg p-3 shadow-lg z-50 whitespace-nowrap text-xs w-max">
          <div className="font-bold mb-2">{pokemon.name}</div>
          <div className="space-y-1">
            <div className="flex gap-2">
              <span>HP: {pokemon.stats.hp}</span>
              <span>ATK: {pokemon.stats.attack}</span>
              <span>DEF: {pokemon.stats.defense}</span>
            </div>
            <div className="flex gap-2">
              <span>SP.ATK: {pokemon.stats.sp_atk}</span>
              <span>SP.DEF: {pokemon.stats.sp_def}</span>
              <span>SPD: {pokemon.stats.speed}</span>
            </div>
          </div>
          {/* Tooltip Arrow */}
          <div className="absolute top-full left-1/2 transform -translate-x-1/2 border-4 border-transparent border-t-gray-900"></div>
        </div>
      )}
    </div>
  );
}
