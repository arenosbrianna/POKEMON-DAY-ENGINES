export interface PokemonStats {
  hp: number;
  attack: number;
  defense: number;
  sp_atk: number;
  sp_def: number;
  speed: number;
}

export interface Pokemon {
  id: number;
  name: string;
  type?: string[];
  types?: string[];  // Some endpoints may use 'types' instead of 'type'
  native_region?: string;  // The region where Pokemon first appears (e.g., 'kanto', 'hoenn')
  stats?: PokemonStats;
  height?: number;  // Height in meters
  weight?: number;  // Weight in kilograms
  abilities?: string[];
  imageUrl?: string;
}

export interface Team {
  id?: string;
  name?: string;
  pokemon: Pokemon[];
  specialization?: string;
  region?: string;
  difficulty?: string;
  timestamp?: string;
}

export interface TeamGenerationRequest {
  region: string;
  specialization: string;
  difficulty?: string;
}

export interface TeamGenerationResponse {
  team: Pokemon[];
  specialization: string;
  region: string;
  difficulty: string;
  timestamp: string;
}

export interface ChallengerSelectionRequest {
  gym_leader_team: Pokemon[];
  strategy?: string;
  region?: string;
}

export interface ChallengerSelectionResponse {
  gym_leader_team: Pokemon[];
  challenger_region: string;
  challenger_team: Pokemon[];
  strategy: string;
  model_used: string;
  matchup_analysis: {
    matchups: Array<{
      challenger_pokemon: string;
      gym_leader_pokemon: string;
      challenger_types: string[];
      gym_leader_types: string[];
      type_advantage: number;
      stat_advantage: {
        challenger_stats: PokemonStats;
        gym_leader_stats: PokemonStats;
      };
    }>;
    total_matchups: number;
    summary: string;
  };
  counter_scores: Array<{
    pokemon_name: string;
    pokemon_native_region: string;
    counter_score: number;
    types: string[];
    stats: PokemonStats;
  }>;
  timestamp: string;
}

export interface BattlePredictionRequest {
  match_id?: string;
  gym_leader_name: string;
  challenger_name: string;
  gym_leader_region?: string;
  gym_leader_type?: string;
  challenger_region?: string;
  team_a: Pokemon[];
  team_b: Pokemon[];
  engines_used?: string[];
}

export interface BattlePredictionResponse {
  match_id: string;
  gym_leader_name: string;
  challenger_name: string;
  gym_leader_region?: string;
  gym_leader_type?: string;
  challenger_region?: string;
  gym_leader_team: Pokemon[];
  challenger_team: Pokemon[];
  engines_used: string[];
  predicted_winner: string;
  confidence_score: number;
  prediction_reason: string;
  timestamp: string;
}

export interface BattleResultRequest {
  match_id: string;
  actual_winner: string;
  correct?: boolean;
  replay_link?: string;
  screenshot_link?: string;
  final_score?: string;
  number_of_turns?: number;
}

export interface BattleResultResponse {
  match_id: string;
  predicted_winner: string;
  actual_winner: string;
  correct: boolean;
  replay_link?: string;
  screenshot_link?: string;
  final_score?: string;
  number_of_turns?: number;
  timestamp: string;
}

export interface SystemInfo {
  specializations: string[];
  regions: string[];
  strategies: string[];
  difficulties: string[];
}
