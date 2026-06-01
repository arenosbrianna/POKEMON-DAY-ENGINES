import React from 'react';
import { Pokemon } from '@/types';
import PokemonCard from './PokemonCard';

interface TeamDisplayProps {
  team: Pokemon[];
  title?: string;
  onPokemonClick?: (pokemon: Pokemon, index: number) => void;
}

export default function TeamDisplay({ team, title, onPokemonClick }: TeamDisplayProps) {
  return (
    <div className="bg-gray-800 rounded-lg p-6 shadow-lg">
      {title && <h2 className="text-2xl font-bold mb-4 text-pokemon-primary">{title}</h2>}

      {team.length === 0 ? (
        <div className="text-center py-8 text-gray-400">
          <p className="text-lg">No Pokemon in this team yet</p>
          <p className="text-sm mt-2">Generate a team to get started</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {team.map((pokemon, index) => (
            <div key={index} onClick={() => onPokemonClick?.(pokemon, index)}>
              <PokemonCard pokemon={pokemon} />
            </div>
          ))}
        </div>
      )}

      {team.length > 0 && (
        <div className="mt-6 pt-4 border-t border-gray-700">
          <p className="text-gray-300 text-sm">
            Total Pokemon: <span className="font-bold text-pokemon-primary">{team.length}</span>
          </p>
        </div>
      )}
    </div>
  );
}
