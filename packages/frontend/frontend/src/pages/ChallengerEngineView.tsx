import React, { useState, useEffect } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { useAppStore } from '@/stores/appStore';
import { pokemonAPI } from '@/services/api';
import LoadingSpinner from '@/components/LoadingSpinner';
import ErrorAlert from '@/components/ErrorAlert';
import TeamDisplay from '@/components/TeamDisplay';
import { Pokemon, ChallengerSelectionResponse } from '@/types';

export default function ChallengerEngineView() {
  const [selectedStrategy, setSelectedStrategy] = useState('balanced');
  const [selectedRegion, setSelectedRegion] = useState('hoenn');
  const [errorMessage, setErrorMessage] = useState('');
  const [challengerResponse, setChallengerResponse] = useState<ChallengerSelectionResponse | null>(null);

  const gymLeaderTeam = useAppStore((state) => state.currentGymLeaderTeam);
  const setChallengerTeam = useAppStore((state) => state.setChallengerTeam);
  const currentChallengerTeam = useAppStore((state) => state.currentChallengerTeam);

  // Fetch available strategies
  const { data: strategies } = useQuery({
    queryKey: ['strategies'],
    queryFn: () => pokemonAPI.getStrategies(),
  });

  // Fetch available regions
  const { data: regions } = useQuery({
    queryKey: ['challengerRegions'],
    queryFn: () => pokemonAPI.getChallengerRegions(),
  });

  // Select challenger mutation
  const selectChallengerMutation = useMutation({
    mutationFn: () =>
      pokemonAPI.selectChallenger({
        gym_leader_team: gymLeaderTeam,
        strategy: selectedStrategy,
        region: selectedRegion,
      }),
    onSuccess: (data) => {
      setChallengerTeam(data.challenger_team);
      setChallengerResponse(data);
      setErrorMessage('');
    },
    onError: (error) => {
      setErrorMessage(pokemonAPI.getErrorMessage(error));
    },
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-red-600 mb-2">Challenger Engine</h1>
        <p className="text-gray-700">Select strategic teams that counter Gym Leaders</p>
      </div>

      {/* Error Alert */}
      {errorMessage && (
        <ErrorAlert message={errorMessage} onDismiss={() => setErrorMessage('')} />
      )}

      {/* Current Gym Leader Team */}
      {gymLeaderTeam.length > 0 && (
        <TeamDisplay team={gymLeaderTeam} title="Current Gym Leader Team" />
      )}

      {/* Controls */}
      <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
        {gymLeaderTeam.length === 0 ? (
          <div className="text-center py-8 text-gray-700">
            <p className="text-lg mb-2">No Gym Leader team selected</p>
            <p className="text-sm">Go to the Team Engine and generate a team first</p>
          </div>
        ) : (
          <>
            <div className="mb-6">
              <label className="block text-sm font-semibold text-gray-800 mb-2">
                Challenger Region
              </label>
              <select
                value={selectedRegion}
                onChange={(e) => setSelectedRegion(e.target.value)}
                className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition mb-6"
              >
                {regions && regions.regions && regions.regions.length > 0 ? (
                  regions.regions.map((region) => (
                    <option key={region} value={region}>
                      {region.charAt(0).toUpperCase() + region.slice(1)}
                    </option>
                  ))
                ) : (
                  <>
                    <option value="hoenn">Hoenn</option>
                    <option value="sinnoh">Sinnoh</option>
                    <option value="galar">Galar</option>
                  </>
                )}
              </select>
            </div>

            <div className="mb-6">
              <label className="block text-sm font-semibold text-gray-800 mb-2">
                Challenger Strategy
              </label>
              <div className="grid grid-cols-3 gap-4">
                {strategies && strategies.strategies && strategies.strategies.length > 0 ? (
                  strategies.strategies.map((strategy) => (
                    <button
                      key={strategy}
                      onClick={() => setSelectedStrategy(strategy)}
                      className={`px-4 py-3 rounded-lg font-semibold transition transform hover:scale-105 ${
                        selectedStrategy === strategy
                          ? 'bg-red-600 text-white ring-2 ring-red-800'
                          : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
                      }`}
                    >
                      {strategy.charAt(0).toUpperCase() + strategy.slice(1)}
                    </button>
                  ))
                ) : (
                  <>
                    <button
                      onClick={() => setSelectedStrategy('balanced')}
                      className={`px-4 py-3 rounded-lg font-semibold transition transform hover:scale-105 ${
                        selectedStrategy === 'balanced'
                          ? 'bg-red-600 text-white ring-2 ring-red-800'
                          : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
                      }`}
                    >
                      Balanced
                    </button>
                    <button
                      onClick={() => setSelectedStrategy('offensive')}
                      className={`px-4 py-3 rounded-lg font-semibold transition transform hover:scale-105 ${
                        selectedStrategy === 'offensive'
                          ? 'bg-red-600 text-white ring-2 ring-red-800'
                          : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
                      }`}
                    >
                      Offensive
                    </button>
                    <button
                      onClick={() => setSelectedStrategy('defensive')}
                      className={`px-4 py-3 rounded-lg font-semibold transition transform hover:scale-105 ${
                        selectedStrategy === 'defensive'
                          ? 'bg-red-600 text-white ring-2 ring-red-800'
                          : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
                      }`}
                    >
                      Defensive
                    </button>
                  </>
                )}
              </div>
            </div>

            {/* Select Button */}
            <button
              onClick={() => selectChallengerMutation.mutate()}
              disabled={selectChallengerMutation.isPending}
              className="w-full px-6 py-3 bg-red-600 text-white font-bold rounded-lg hover:bg-red-700 hover:shadow-lg hover:scale-105 transition transform disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {selectChallengerMutation.isPending ? 'Selecting...' : 'Select Challenger Team'}
            </button>
          </>
        )}
      </div>

      {/* Loading State */}
      {selectChallengerMutation.isPending && (
        <LoadingSpinner message="Selecting challenger team..." />
      )}

      {/* Challenger Team Display */}
      {currentChallengerTeam.length > 0 && (
        <TeamDisplay team={currentChallengerTeam} title="Recommended Challenger Team" />
      )}

      {/* Detailed Analysis */}
      {challengerResponse && (
        <div className="space-y-6">
          {/* Model Information */}
          <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
            <h2 className="text-2xl font-bold mb-4 text-red-600">Analysis Details</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <div className="bg-gray-100 rounded p-4">
                <p className="text-gray-600 text-sm">Challenger Region</p>
                <p className="text-gray-800 font-bold text-lg">{challengerResponse.challenger_region.toUpperCase()}</p>
              </div>
              <div className="bg-gray-100 rounded p-4">
                <p className="text-gray-600 text-sm">Strategy Used</p>
                <p className="text-gray-800 font-bold text-lg">{challengerResponse.strategy.charAt(0).toUpperCase() + challengerResponse.strategy.slice(1)}</p>
              </div>
              <div className="bg-gray-100 rounded p-4 md:col-span-2">
                <p className="text-gray-600 text-sm">Model Used</p>
                <p className="text-gray-800 font-bold">{challengerResponse.model_used}</p>
              </div>
            </div>
          </div>

          {/* Counter Scores */}
          <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
            <h3 className="text-xl font-bold mb-4 text-red-600">Counter Scores</h3>
            <div className="space-y-3">
              {challengerResponse.counter_scores.map((score, idx) => (
                <div key={idx} className="bg-gray-100 rounded p-4">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <p className="font-bold text-gray-800">{score.pokemon_name}</p>
                      <p className="text-gray-600 text-sm">Native Region: {score.pokemon_native_region.toUpperCase()}</p>
                      <p className="text-gray-600 text-sm">Types: {score.types.join(', ')}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-red-600 font-bold text-lg">{score.counter_score}</p>
                      <p className="text-gray-600 text-xs">Counter Score</p>
                    </div>
                  </div>
                  <div className="grid grid-cols-3 gap-2 text-xs text-gray-700">
                    <div>HP: {score.stats.hp}</div>
                    <div>ATK: {score.stats.attack}</div>
                    <div>DEF: {score.stats.defense}</div>
                    <div>SP.ATK: {score.stats.sp_atk}</div>
                    <div>SP.DEF: {score.stats.sp_def}</div>
                    <div>SPD: {score.stats.speed}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Matchup Analysis */}
          <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
            <h3 className="text-xl font-bold mb-4 text-red-600">Matchup Analysis</h3>
            <p className="text-gray-700 text-sm mb-4">{challengerResponse.matchup_analysis.summary}</p>
            <div className="space-y-3 max-h-96 overflow-y-auto">
              {challengerResponse.matchup_analysis.matchups.map((matchup, idx) => (
                <div key={idx} className="bg-gray-100 rounded p-4">
                  <div className="flex justify-between items-center mb-2">
                    <div>
                      <p className="font-bold text-gray-800">{matchup.challenger_pokemon}</p>
                      <p className="text-gray-600 text-sm">Types: {matchup.challenger_types.join(', ')}</p>
                    </div>
                    <div className="text-center">
                      <p className={`font-bold text-lg ${matchup.type_advantage > 0 ? 'text-green-600' : matchup.type_advantage < 0 ? 'text-red-600' : 'text-gray-600'}`}>
                        {matchup.type_advantage > 0 ? '+' : ''}{matchup.type_advantage.toFixed(1)}
                      </p>
                      <p className="text-gray-600 text-xs">Type Advantage</p>
                    </div>
                    <div>
                      <p className="font-bold text-gray-800 text-right">{matchup.gym_leader_pokemon}</p>
                      <p className="text-gray-600 text-sm text-right">Types: {matchup.gym_leader_types.join(', ')}</p>
                    </div>
                  </div>
                  <div className="text-xs text-gray-600 mt-2 pt-2 border-t border-gray-300">
                    <p>Stat Comparison: Challenger ATK {matchup.stat_advantage.challenger_stats.attack} vs Gym Leader ATK {matchup.stat_advantage.gym_leader_stats.attack}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
