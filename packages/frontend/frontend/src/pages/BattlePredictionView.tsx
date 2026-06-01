import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useAppStore } from '@/stores/appStore';
import { pokemonAPI } from '@/services/api';
import LoadingSpinner from '@/components/LoadingSpinner';
import ErrorAlert from '@/components/ErrorAlert';
import TeamDisplay from '@/components/TeamDisplay';
import { Zap, TrendingUp, TrendingDown, CheckCircle, XCircle } from 'lucide-react';
import { BattlePredictionResponse, BattleResultResponse } from '@/types';

export default function BattlePredictionView() {
  const [errorMessage, setErrorMessage] = useState('');
  const [matchId, setMatchId] = useState('');
  const [actualWinner, setActualWinner] = useState('');
  const [replayLink, setReplayLink] = useState('');
  const [screenshotLink, setScreenshotLink] = useState('');
  const [finalScore, setFinalScore] = useState('');
  const [numberOfTurns, setNumberOfTurns] = useState('');
  const [battleResult, setBattleResult] = useState<BattleResultResponse | null>(null);
  const [prediction, setPrediction] = useState<BattlePredictionResponse | null>(null);

  const queryClient = useQueryClient();
  const gymLeaderTeam = useAppStore((state) => state.currentGymLeaderTeam);
  const challengerTeam = useAppStore((state) => state.currentChallengerTeam);

  // Fetch battle metrics
  const { data: metrics } = useQuery({
    queryKey: ['battleMetrics'],
    queryFn: () => pokemonAPI.getBattleMetrics(),
  });

  // Predict battle mutation
  const predictBattleMutation = useMutation({
    mutationFn: () =>
      pokemonAPI.predictBattle({
        match_id: matchId || `match_${Date.now()}`,
        gym_leader_name: 'Gym Leader',
        challenger_name: 'Challenger',
        gym_leader_region: 'hoenn',
        gym_leader_type: 'fire',
        challenger_region: 'hoenn',
        team_a: gymLeaderTeam,
        team_b: challengerTeam,
        engines_used: ['Team Engine', 'Challenger Selection Engine'],
      }),
    onSuccess: (data) => {
      setPrediction(data);
      setMatchId(data.match_id);
      setErrorMessage('');
    },
    onError: (error) => {
      setErrorMessage(pokemonAPI.getErrorMessage(error));
    },
  });

  // Record battle result mutation
  const recordResultMutation = useMutation({
    mutationFn: () =>
      pokemonAPI.recordBattleResult({
        match_id: matchId,
        actual_winner: actualWinner,
        replay_link: replayLink || undefined,
        screenshot_link: screenshotLink || undefined,
        final_score: finalScore || undefined,
        number_of_turns: numberOfTurns ? parseInt(numberOfTurns) : undefined,
      }),
    onSuccess: (data) => {
      setBattleResult(data);
      setErrorMessage('');
      // Reset form
      setActualWinner('');
      setReplayLink('');
      setScreenshotLink('');
      setFinalScore('');
      setNumberOfTurns('');
      // Invalidate metrics query to refetch updated data
      queryClient.invalidateQueries({ queryKey: ['battleMetrics'] });
    },
    onError: (error) => {
      setErrorMessage(pokemonAPI.getErrorMessage(error));
    },
  });

  const canPredict = gymLeaderTeam.length > 0 && challengerTeam.length > 0;
  const canRecordResult = prediction && matchId && actualWinner;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-red-600 mb-2">Battle Prediction</h1>
        <p className="text-gray-700">Predict battle outcomes and record actual results</p>
      </div>

      {/* Error Alert */}
      {errorMessage && (
        <ErrorAlert message={errorMessage} onDismiss={() => setErrorMessage('')} />
      )}

      {/* Teams Display */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Gym Leader Team */}
        {gymLeaderTeam.length > 0 ? (
          <TeamDisplay team={gymLeaderTeam} title="Gym Leader Team" compact showTooltip />
        ) : (
          <div className="bg-white rounded-lg p-4 shadow-lg text-center text-gray-700 border-4 border-red-600">
            <p className="text-sm">No Gym Leader team</p>
          </div>
        )}

        {/* Challenger Team */}
        {challengerTeam.length > 0 ? (
          <TeamDisplay team={challengerTeam} title="Challenger Team" compact showTooltip />
        ) : (
          <div className="bg-white rounded-lg p-4 shadow-lg text-center text-gray-700 border-4 border-red-600">
            <p className="text-sm">No Challenger team</p>
          </div>
        )}
      </div>

      {/* Prediction Controls */}
      <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
        {!canPredict ? (
          <div className="text-center py-8 text-gray-700">
            <p className="text-lg mb-2">Teams required for prediction</p>
            <p className="text-sm">Generate both Gym Leader and Challenger teams first</p>
          </div>
        ) : (
          <button
            onClick={() => predictBattleMutation.mutate()}
            disabled={predictBattleMutation.isPending}
            className="w-full px-6 py-3 bg-red-600 text-white font-bold rounded-lg hover:bg-red-700 hover:shadow-lg hover:scale-105 transition transform disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <Zap size={20} />
            {predictBattleMutation.isPending ? 'Predicting...' : 'Predict Battle'}
          </button>
        )}
      </div>

      {/* Loading State */}
      {predictBattleMutation.isPending && (
        <LoadingSpinner message="Analyzing battle..." />
      )}

      {/* Battle Prediction Results */}
      {prediction && (
        <div className="space-y-6">
          {/* Prediction Header */}
          <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div>
                <p className="text-gray-600 text-sm">Match ID</p>
                <p className="text-gray-800 font-bold">{prediction.match_id}</p>
              </div>
              <div>
                <p className="text-gray-600 text-sm">Prediction Time</p>
                <p className="text-gray-800 font-bold">{new Date(prediction.timestamp).toLocaleString()}</p>
              </div>
            </div>
          </div>

          {/* Winner Card */}
          <div className="bg-red-600 rounded-lg p-8 shadow-lg">
            <div className="text-center">
              <p className="text-white text-sm font-semibold mb-2">Predicted Winner</p>
              <h2 className="text-4xl font-bold text-white mb-4">
                {prediction.predicted_winner}
              </h2>
              <div className="flex items-center justify-center gap-2">
                <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                  <div
                    className="bg-green-500 h-full transition-all duration-500"
                    style={{
                      width: `${Math.round(prediction.confidence_score * 100)}%`,
                    }}
                  />
                </div>
                <span className="text-white font-bold text-xl">
                  {Math.round(prediction.confidence_score * 100)}%
                </span>
              </div>
            </div>
          </div>

          {/* Prediction Analysis */}
          <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
            <h3 className="text-2xl font-bold text-red-600 mb-4">Prediction Analysis</h3>
            <div className="space-y-4">
              <div className="bg-gray-100 rounded p-4">
                <p className="text-gray-600 text-sm mb-2">Prediction Reason</p>
                <p className="text-gray-800">{prediction.prediction_reason}</p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-gray-100 rounded p-4">
                  <p className="text-gray-600 text-sm mb-1">Gym Leader Region</p>
                  <p className="text-red-600 font-bold">{prediction.gym_leader_region?.toUpperCase()}</p>
                </div>
                <div className="bg-gray-100 rounded p-4">
                  <p className="text-gray-600 text-sm mb-1">Challenger Region</p>
                  <p className="text-red-600 font-bold">{prediction.challenger_region?.toUpperCase()}</p>
                </div>
              </div>
            </div>
          </div>

          {/* Battle Result Recording */}
          {!battleResult && (
            <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
              <h3 className="text-2xl font-bold text-red-600 mb-4">Record Battle Result</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-semibold text-gray-800 mb-2">
                    Actual Winner
                  </label>
                  <select
                    value={actualWinner}
                    onChange={(e) => setActualWinner(e.target.value)}
                    className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
                  >
                    <option value="">Select winner...</option>
                    <option value="Gym Leader">Gym Leader</option>
                    <option value="Challenger">Challenger</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-semibold text-gray-800 mb-2">
                    Replay Link (Optional)
                  </label>
                  <input
                    type="url"
                    value={replayLink}
                    onChange={(e) => setReplayLink(e.target.value)}
                    placeholder="https://pokemonshowdown.com/replay/..."
                    className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
                  />
                </div>

                <div>
                  <label className="block text-sm font-semibold text-gray-800 mb-2">
                    Screenshot Link (Optional)
                  </label>
                  <input
                    type="url"
                    value={screenshotLink}
                    onChange={(e) => setScreenshotLink(e.target.value)}
                    placeholder="https://..."
                    className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-semibold text-gray-800 mb-2">
                      Final Score (Optional)
                    </label>
                    <input
                      type="text"
                      value={finalScore}
                      onChange={(e) => setFinalScore(e.target.value)}
                      placeholder="e.g., 2-0"
                      className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-semibold text-gray-800 mb-2">
                      Number of Turns (Optional)
                    </label>
                    <input
                      type="number"
                      value={numberOfTurns}
                      onChange={(e) => setNumberOfTurns(e.target.value)}
                      placeholder="e.g., 15"
                      className="w-full px-4 py-2 rounded-lg bg-white text-gray-800 border-3 border-gray-400 hover:border-red-600 focus:outline-none focus:ring-2 focus:ring-red-600 transition"
                    />
                  </div>
                </div>

                <button
                  onClick={() => recordResultMutation.mutate()}
                  disabled={!canRecordResult || recordResultMutation.isPending}
                  className="w-full px-6 py-3 bg-red-600 text-white font-bold rounded-lg hover:bg-red-700 hover:shadow-lg hover:scale-105 transition transform disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {recordResultMutation.isPending ? 'Recording...' : 'Record Battle Result'}
                </button>
              </div>
            </div>
          )}

          {/* Battle Result Display */}
          {battleResult && (
            <div className={`rounded-lg p-6 shadow-lg border-4 ${battleResult.correct ? 'border-green-600 bg-green-50' : 'border-red-600 bg-red-50'}`}>
              <div className="flex items-center gap-4 mb-4">
                {battleResult.correct ? (
                  <CheckCircle size={32} className="text-green-600" />
                ) : (
                  <XCircle size={32} className="text-red-600" />
                )}
                <div>
                  <p className="text-sm font-semibold text-gray-700">Prediction Result</p>
                  <p className={`text-2xl font-bold ${battleResult.correct ? 'text-green-600' : 'text-red-600'}`}>
                    {battleResult.correct ? 'CORRECT' : 'INCORRECT'}
                  </p>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-white rounded p-3 border-2 border-gray-300">
                  <p className="text-gray-600 text-sm">Predicted</p>
                  <p className="text-gray-800 font-bold">{battleResult.predicted_winner}</p>
                </div>
                <div className="bg-white rounded p-3 border-2 border-gray-300">
                  <p className="text-gray-600 text-sm">Actual</p>
                  <p className="text-gray-800 font-bold">{battleResult.actual_winner}</p>
                </div>
              </div>
            </div>
          )}

          {/* Model Metrics */}
          {metrics && (
            <div className="bg-white rounded-lg p-6 shadow-lg border-4 border-red-600">
              <h3 className="text-2xl font-bold text-red-600 mb-4">Model Performance</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-gray-100 rounded p-4">
                  <p className="text-gray-600 text-sm">Accuracy</p>
                  <p className="text-red-600 font-bold text-lg">{(metrics.accuracy * 100).toFixed(1)}%</p>
                </div>
                <div className="bg-gray-100 rounded p-4">
                  <p className="text-gray-600 text-sm">F1-Score</p>
                  <p className="text-red-600 font-bold text-lg">{metrics.f1_score.toFixed(3)}</p>
                </div>
                <div className="bg-gray-100 rounded p-4">
                  <p className="text-gray-600 text-sm">Total Battles</p>
                  <p className="text-red-600 font-bold text-lg">{metrics.total_battles}</p>
                </div>
                <div className="bg-gray-100 rounded p-4">
                  <p className="text-gray-600 text-sm">Wins</p>
                  <p className="text-red-600 font-bold text-lg">{metrics.true_positives}</p>
                </div>
              </div>
              {metrics.confusion_matrix && (
                <div className="mt-4 bg-gray-100 rounded p-4">
                  <p className="text-gray-600 text-sm mb-2">Confusion Matrix</p>
                  <div className="grid grid-cols-2 gap-2 text-sm">
                    <div className="bg-white rounded p-2 border-2 border-gray-300">
                      <p className="text-gray-800">True Negatives: {metrics.true_negatives}</p>
                    </div>
                    <div className="bg-white rounded p-2 border-2 border-gray-300">
                      <p className="text-gray-800">False Positives: {metrics.false_positives}</p>
                    </div>
                    <div className="bg-white rounded p-2 border-2 border-gray-300">
                      <p className="text-gray-800">False Negatives: {metrics.false_negatives}</p>
                    </div>
                    <div className="bg-white rounded p-2 border-2 border-gray-300">
                      <p className="text-gray-800">True Positives: {metrics.true_positives}</p>
                    </div>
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
