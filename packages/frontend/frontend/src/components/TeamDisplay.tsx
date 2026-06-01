import React from 'react';
import { Pokemon } from '@/types';
import PokemonCard from './PokemonCard';

interface TeamDisplayProps {
  team: Pokemon[];
  title?: string;
  onPokemonClick?: (pokemon: Pokemon, index: number) => void;
  compact?: boolean;
  showTooltip?: boolean;
}

export default function TeamDisplay({ team, title, onPokemonClick, compact, showTooltip }: TeamDisplayProps) {
  return (
    <div className={`${compact ? 'bg-white rounded-lg p-4 shadow-lg' : 'bg-white rounded-lg p-6 shadow-lg'}`}>
      {title && <h2 className={`${compact ? 'text-lg font-bold mb-3 text-black' : 'text-2xl font-bold mb-4 text-black'}`}>{title}</h2>}

      {team.length === 0 ? (
        <div className={`text-center py-8 ${compact ? 'text-gray-700' : 'text-gray-700'}`}>
          <p className={compact ? 'text-sm' : 'text-lg'}>No Pokemon in this team yet</p>
          <p className={`mt-2 ${compact ? 'text-xs' : 'text-sm'}`}>Generate a team to get started</p>
        </div>
      ) : (
        <div className={compact ? 'grid grid-cols-3 gap-3' : 'grid grid-cols-3 gap-4'}>
          {team.map((pokemon, index) => (
            <div key={index} onClick={() => onPokemonClick?.(pokemon, index)} className={compact ? 'w-full' : 'w-full'}>
              <PokemonCard pokemon={pokemon} compact={compact} showTooltip={showTooltip} />
            </div>
          ))}
        </div>
      )}

      {team.length > 0 && (
        <div className={`mt-4 pt-3 border-t ${compact ? 'border-gray-300' : 'border-gray-300'}`}>
          <p className={`text-sm ${compact ? 'text-gray-700' : 'text-gray-700'}`}>
            Total Pokemon: <span className={`font-bold ${compact ? 'text-black' : 'text-black'}`}>{team.length}</span>
          </p>
        </div>
      )}
    </div>
  );
}
