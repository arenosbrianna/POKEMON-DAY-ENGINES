import { create } from 'zustand';
import { Pokemon, Team, SystemInfo } from '@/types';

interface AppState {
  // System Info
  systemInfo: SystemInfo | null;
  setSystemInfo: (info: SystemInfo) => void;

  // Current Teams
  currentGymLeaderTeam: Pokemon[];
  currentChallengerTeam: Pokemon[];
  setGymLeaderTeam: (team: Pokemon[]) => void;
  setChallengerTeam: (team: Pokemon[]) => void;

  // UI State
  loading: boolean;
  error: string | null;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;

  // Battle Results
  lastBattlePrediction: any | null;
  setLastBattlePrediction: (prediction: any) => void;

  // Clear all state
  reset: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Initial State
  systemInfo: null,
  currentGymLeaderTeam: [],
  currentChallengerTeam: [],
  loading: false,
  error: null,
  lastBattlePrediction: null,

  // Setters
  setSystemInfo: (info) => set({ systemInfo: info }),
  setGymLeaderTeam: (team) => set({ currentGymLeaderTeam: team }),
  setChallengerTeam: (team) => set({ currentChallengerTeam: team }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
  setLastBattlePrediction: (prediction) => set({ lastBattlePrediction: prediction }),

  // Reset
  reset: () =>
    set({
      currentGymLeaderTeam: [],
      currentChallengerTeam: [],
      lastBattlePrediction: null,
      error: null,
    }),
}));
