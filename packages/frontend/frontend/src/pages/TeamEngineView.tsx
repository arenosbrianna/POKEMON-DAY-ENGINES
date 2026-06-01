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
        <h1 className="text-4xl font-bold text-red-600 mb-2">Team Engine</h1>
        <p className="text-gray-700">Generate strategic Gym Leader teams</p>
      </div>

      {/* Error Alert */}
      {errorMessage && (
        <ErrorAlert message={errorMessage} onDismiss={() => setErrorMessage('')} />
      )}

      {/* Controls */}
      <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          {/* Region Select */}
          <div>
            <label className="block text-sm font-semibold text-gray-800 mb-2">
              Region
            </label>
            <select
              value={selectedRegion}
              onChange={(e) => setSelectedRegion(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
            >
              {regions && regions.regions && regions.regions.length > 0 ? (
                regions.regions.map((region) => (
                  <option key={region} value={region}>
                    {region}
                  </option>
                ))
              ) : (
                <>
                  <option value="Hoenn">Hoenn</option>
                  <option value="Sinnoh">Sinnoh</option>
                  <option value="Unova">Unova</option>
                  <option value="Kalos">Kalos</option>
                  <option value="Alola">Alola</option>
                  <option value="Galar">Galar</option>
                </>
              )}
            </select>
          </div>

          {/* Specialization Select */}
          <div>
            <label className="block text-sm font-semibold text-gray-800 mb-2">
              Type Specialization
            </label>
            <select
              value={selectedSpecialization}
              onChange={(e) => setSelectedSpecialization(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
            >
              {specializations && specializations.specializations && specializations.specializations.length > 0 ? (
                specializations.specializations.map((spec) => (
                  <option key={spec} value={spec}>
                    {spec}
                  </option>
                ))
              ) : (
                <>
                  <option value="fire">Fire</option>
                  <option value="water">Water</option>
                  <option value="grass">Grass</option>
                  <option value="electric">Electric</option>
                  <option value="psychic">Psychic</option>
                  <option value="dragon">Dragon</option>
                </>
              )}
            </select>
          </div>

          {/* Difficulty Select */}
          <div>
            <label className="block text-sm font-semibold text-gray-800 mb-2">
              Difficulty
            </label>
            <select
              value={selectedDifficulty}
              onChange={(e) => setSelectedDifficulty(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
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
          className="w-full px-6 py-3 bg-red-600 text-white font-bold rounded-lg hover:bg-red-700 hover:shadow-lg hover:scale-105 transition transform disabled:opacity-50 disabled:cursor-not-allowed"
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
