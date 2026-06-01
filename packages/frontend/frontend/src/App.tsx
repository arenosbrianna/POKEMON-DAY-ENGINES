import React, { useEffect } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { useAppStore } from '@/stores/appStore';
import { pokemonAPI } from '@/services/api';
import Navigation from '@/components/Navigation';
import TeamEngineView from '@/pages/TeamEngineView';
import ChallengerEngineView from '@/pages/ChallengerEngineView';
import BattlePredictionView from '@/pages/BattlePredictionView';
import Dashboard from '@/pages/Dashboard';
import './App.css';

function App() {
  const setSystemInfo = useAppStore((state) => state.setSystemInfo);

  // Fetch system info on app load
  const { data: healthData } = useQuery({
    queryKey: ['health'],
    queryFn: () => pokemonAPI.healthCheck(),
    refetchInterval: 30000, // Check health every 30 seconds
  });

  const { data: systemInfo } = useQuery({
    queryKey: ['systemInfo'],
    queryFn: () => pokemonAPI.getSystemInfo(),
    enabled: !!healthData,
  });

  useEffect(() => {
    if (systemInfo) {
      setSystemInfo(systemInfo);
    }
  }, [systemInfo, setSystemInfo]);

  return (
    <BrowserRouter>
      <div className="min-h-screen" style={{
        background: '#f5f5f5',
        backgroundAttachment: 'fixed'
      }}>
        <Navigation />
        <main className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/team-engine" element={<TeamEngineView />} />
            <Route path="/challenger-engine" element={<ChallengerEngineView />} />
            <Route path="/battle-prediction" element={<BattlePredictionView />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
