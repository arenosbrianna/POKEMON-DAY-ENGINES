import React, { useState } from 'react';
import clsx from 'clsx';
import { Pokemon } from '@/types';

interface PokemonCardProps {
  pokemon: Pokemon;
  onClick?: () => void;
  selected?: boolean;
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
export default function PokemonCard({ pokemon, onClick, selected = false }: PokemonCardProps) {
  const [expandedStats, setExpandedStats] = useState(false);
  
  // Handle both 'type' and 'types' field names
  const pokemonTypes = pokemon.types || pokemon.type || [];
  
  // Format native region for display
  const displayRegion = pokemon.native_region 
    ? pokemon.native_region.charAt(0).toUpperCase() + pokemon.native_region.slice(1)
    : 'Unknown';

  return (
    <div
      onClick={onClick}
      className={clsx(
        'rounded-lg p-4 cursor-pointer transition transform hover:scale-105',
        selected
          ? 'ring-2 ring-pokemon-primary bg-gray-800 shadow-lg'
          : 'bg-gray-800 hover:bg-gray-700 shadow-md'
      )}
    >
      {/* Image */}
      {pokemon.imageUrl && (
        <div className="mb-3 h-24 bg-gray-700 rounded flex items-center justify-center">
          <img src={pokemon.imageUrl} alt={pokemon.name} className="h-20 w-20" />
        </div>
      )}

      {/* Header: Name and ID */}
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-bold text-lg capitalize text-white truncate flex-1">
          {pokemon.name}
        </h3>
        <span className="text-xs text-gray-400 ml-2 whitespace-nowrap">#{pokemon.id}</span>
      </div>

      {/* Native Region Badge */}
      {pokemon.native_region && (
        <div className="text-xs bg-blue-900 text-blue-200 px-2 py-1 rounded inline-block mb-2">
          Region: {displayRegion}
        </div>
      )}

      {/* Types */}
      <div className="flex flex-wrap gap-1 mb-3">
        {pokemonTypes.map((t) => (
          <span
            key={t}
            className={clsx(
              'text-xs font-semibold px-2 py-1 rounded capitalize text-white',
              typeColors[t.toLowerCase()] || 'bg-gray-600'
            )}
          >
            {t}
          </span>
        ))}
      </div>

      {/* Stats Section */}
      {pokemon.stats && (
        <div className="text-xs text-gray-300 space-y-1 border-t border-gray-700 pt-3">
          {/* Core Stats (always shown) */}
          <div className="flex justify-between">
            <span>HP:</span>
            <span className="font-semibold text-red-400">{pokemon.stats.hp}</span>
          </div>
          <div className="flex justify-between">
            <span>ATK:</span>
            <span className="font-semibold text-orange-400">{pokemon.stats.attack}</span>
          </div>
          <div className="flex justify-between">
            <span>DEF:</span>
            <span className="font-semibold text-blue-400">{pokemon.stats.defense}</span>
          </div>

          {/* Expandable Button for Full Stats */}
          <button
            onClick={(e) => {
              e.stopPropagation();
              setExpandedStats(!expandedStats);
            }}
            className="mt-2 w-full text-xs py-1 px-2 bg-gray-700 hover:bg-gray-600 rounded transition text-gray-300 hover:text-white"
          >
            {expandedStats ? '▼ Hide Full Stats' : '▶ Show Full Stats'}
          </button>

          {/* Extended Stats (shown when expanded) */}
          {expandedStats && (
            <div className="space-y-1 mt-2 pt-2 border-t border-gray-700">
              <div className="flex justify-between">
                <span>Sp.Atk:</span>
                <span className="font-semibold text-purple-400">{pokemon.stats.sp_atk}</span>
              </div>
              <div className="flex justify-between">
                <span>Sp.Def:</span>
                <span className="font-semibold text-green-400">{pokemon.stats.sp_def}</span>
              </div>
              <div className="flex justify-between">
                <span>Speed:</span>
                <span className="font-semibold text-yellow-400">{pokemon.stats.speed}</span>
              </div>
              
              {/* Additional Info */}
              {pokemon.height && (
                <div className="flex justify-between text-gray-400 text-xs">
                  <span>Height:</span>
                  <span>{pokemon.height}m</span>
                </div>
              )}
              {pokemon.weight && (
                <div className="flex justify-between text-gray-400 text-xs">
                  <span>Weight:</span>
                  <span>{pokemon.weight}kg</span>
                </div>
              )}
              {pokemon.abilities && pokemon.abilities.length > 0 && (
                <div className="flex flex-col text-gray-400 text-xs gap-1">
                  <span>Abilities:</span>
                  <div className="text-gray-300 ml-2">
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
    </div>
  );
}
