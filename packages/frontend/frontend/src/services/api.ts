import axios, { AxiosInstance } from 'axios';
import {
  TeamGenerationRequest,
  TeamGenerationResponse,
  ChallengerSelectionRequest,
  ChallengerSelectionResponse,
  BattlePredictionRequest,
  BattlePredictionResponse,
  BattleResultRequest,
  BattleResultResponse,
  SystemInfo,
} from '@/types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class PokemonEnginesAPI {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  // ==================== Health & Info ====================

  async healthCheck(): Promise<any> {
    const response = await this.api.get('/health');
    return response.data;
  }

  async getSystemInfo(): Promise<SystemInfo> {
    const response = await this.api.get('/info');
    return response.data;
  }

  // ==================== Team Engine ====================

  async generateTeam(request: TeamGenerationRequest): Promise<TeamGenerationResponse> {
    const response = await this.api.post('/api/team/generate', request);
    return response.data;
  }

  async getSpecializations(): Promise<{ specializations: string[] }> {
    const response = await this.api.get('/api/team/specializations');
    return response.data;
  }

  async getRegions(): Promise<{ regions: string[] }> {
    const response = await this.api.get('/api/team/regions');
    return response.data;
  }

  // ==================== Challenger Engine ====================

  async selectChallenger(request: ChallengerSelectionRequest): Promise<ChallengerSelectionResponse> {
    const response = await this.api.post('/api/challenger/select', request);
    return response.data;
  }

  async getChallengerRegions(): Promise<{ regions: string[] }> {
    const response = await this.api.get('/api/challenger/regions');
    return response.data;
  }

  async getStrategies(): Promise<{ strategies: string[] }> {
    const response = await this.api.get('/api/challenger/strategies');
    return response.data;
  }

  // ==================== Battle Prediction ====================

  async predictBattle(request: BattlePredictionRequest): Promise<BattlePredictionResponse> {
    const response = await this.api.post('/api/battle/predict', request);
    return response.data;
  }

  async recordBattleResult(request: BattleResultRequest): Promise<BattleResultResponse> {
    const response = await this.api.post('/api/battle/result', request);
    return response.data;
  }

  async getBattleMetrics(): Promise<any> {
    const response = await this.api.get('/api/battle/metrics');
    return response.data;
  }

  // ==================== Error Handling ====================

  getErrorMessage(error: any): string {
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    }
    if (error.message) {
      return error.message;
    }
    return 'An unknown error occurred';
  }
}

export const pokemonAPI = new PokemonEnginesAPI();
