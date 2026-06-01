import React, { useState, useEffect } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { useAppStore } from '@/stores/appStore';
import { pokemonAPI } from '@/services/api';
import LoadingSpinner from '@/components/LoadingSpinner';
import ErrorAlert from '@/components/ErrorAlert';
import TeamDisplay from '@/components/TeamDisplay';
import { Pokemon } from '@/types';

export default function TeamEngineView() {
  const [selectedRegion, setSelectedRegion] = useState('Hoenn');
  const [selectedSpecialization, setSelectedSpecialization] = useState('');
  const [selectedDifficulty, setSelectedDifficulty] = useState('normal');
  const [errorMessage, setErrorMessage] = useState('');

  const setGymLeaderTeam = useAppStore((state) => state.setGymLeaderTeam);
  const currentTeam = useAppStore((state) => state.currentGymLeaderTeam);

  // Fetch available specializations
  const { data: specializations } = useQuery({
    queryKey: ['specializations'],
    queryFn: () => pokemonAPI.getSpecializations(),
  });

  // Fetch available regions
  const { data: regions } = useQuery({
    queryKey: ['regions'],
    queryFn: () => pokemonAPI.getRegions(),
  });

  // Set default specialization
  useEffect(() => {
    if (specializations && !selectedSpecialization) {
      setSelectedSpecialization(specializations.specializations[0]);
    }
  }, [specializations, selectedSpecialization]);

  // Generate team mutation
  const generateTeamMutation = useMutation({
    mutationFn: () =>
      pokemonAPI.generateTeam({
        region: selectedRegion,
        specialization: selectedSpecialization,
        difficulty: selectedDifficulty,
      }),
    onSuccess: (data) => {
      setGymLeaderTeam(data.team);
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
        <h1 className="text-4xl font-bold text-pokemon-primary mb-2">Team Engine</h1>
        <p className="text-gray-300">Generate strategic Gym Leader teams</p>
      </div>

      {/* Error Alert */}
      {errorMessage && (
        <ErrorAlert message={errorMessage} onDismiss={() => setErrorMessage('')} />
      )}

      {/* Controls */}
      <div className="bg-gray-800 rounded-lg p-6 shadow-lg">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          {/* Region Select */}
          <div>
            <label className="block text-sm font-semibold text-gray-300 mb-2">
              Region
            </label>
            <select
              value={selectedRegion}
              onChange={(e) => setSelectedRegion(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-gray-700 text-white border border-gray-600 hover:border-pokemon-primary focus:outline-none focus:ring-2 focus:ring-pokemon-primary transition"
            >
              {regions?.regions.map((region) => (
                <option key={region} value={region}>
                  {region}
                </option>
              ))}
            </select>
          </div>

          {/* Specialization Select */}
          <div>
            <label className="block text-sm font-semibold text-gray-300 mb-2">
              Type Specialization
            </label>
            <select
              value={selectedSpecialization}
              onChange={(e) => setSelectedSpecialization(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-gray-700 text-white border border-gray-600 hover:border-pokemon-primary focus:outline-none focus:ring-2 focus:ring-pokemon-primary transition"
            >
              {specializations?.specializations.map((spec) => (
                <option key={spec} value={spec}>
                  {spec}
                </option>
              ))}
            </select>
          </div>

          {/* Difficulty Select */}
          <div>
            <label className="block text-sm font-semibold text-gray-300 mb-2">
              Difficulty
            </label>
            <select
              value={selectedDifficulty}
              onChange={(e) => setSelectedDifficulty(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-gray-700 text-white border border-gray-600 hover:border-pokemon-primary focus:outline-none focus:ring-2 focus:ring-pokemon-primary transition"
            >
              <option value="easy">Easy</option>
              <option value="normal">Normal</option>
              <option value="hard">Hard</option>
            </select>
          </div>
        </div>

        {/* Generate Button */}
        <button
          onClick={() => generateTeamMutation.mutate()}
          disabled={generateTeamMutation.isPending}
          className="w-full px-6 py-3 bg-gradient-to-r from-pokemon-primary to-yellow-400 text-gray-900 font-bold rounded-lg hover:shadow-lg hover:scale-105 transition transform disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {generateTeamMutation.isPending ? 'Generating...' : 'Generate Team'}
        </button>
      </div>

      {/* Loading State */}
      {generateTeamMutation.isPending && (
        <LoadingSpinner message="Generating your team..." />
      )}

      {/* Team Display */}
      {currentTeam.length > 0 && (
        <TeamDisplay team={currentTeam} title="Your Gym Leader Team" />
      )}
    </div>
  );
}
