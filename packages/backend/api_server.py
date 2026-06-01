"""
FastAPI Backend for Pokemon Engines - Web Frontend API
Provides REST endpoints for Team Engine, Challenger Engine, and Battle Prediction Engine
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
import json
from datetime import datetime

from team_engine import TeamEngine, GYM_LEADER_SPECIALIZATIONS
from challenger_engine import ChallengerSelectionEngine
from prediction_engine import BattlePredictionEngine
from pokeapi_handler import PokeAPIHandler
from config import CHALLENGER_ALLOWED_REGIONS
from supabase_client import supabase_client
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Pokemon Engines API",
    description="REST API for Pokemon Team Generation, Challenger Selection, and Battle Prediction",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines and API handler
team_engine = TeamEngine()
challenger_engine = ChallengerSelectionEngine()
prediction_engine = BattlePredictionEngine()
pokeapi_handler = PokeAPIHandler()

# ==================== Pydantic Models ====================

class TeamGenerationRequest(BaseModel):
    """Request model for team generation"""
    region: str  # "Hoenn", "Sinnoh", or "Galar"
    specialization: str  # Type specialization
    difficulty: Optional[str] = "normal"  # "easy", "normal", "hard"

class TeamGenerationResponse(BaseModel):
    """Response model for team generation"""
    team: List[Dict[str, Any]]
    specialization: str
    region: str
    difficulty: str
    timestamp: str

class ChallengerSelectionRequest(BaseModel):
    """Request model for challenger selection"""
    gym_leader_team: List[Dict[str, Any]]
    strategy: Optional[str] = "balanced"  # "aggressive", "balanced", "defensive"
    region: Optional[str] = None

class ChallengerSelectionResponse(BaseModel):
    """Response model for challenger selection"""
    gym_leader_team: List[Dict[str, Any]]
    challenger_region: str
    challenger_team: List[Dict[str, Any]]
    strategy: str
    model_used: str
    matchup_analysis: Dict[str, Any]
    counter_scores: List[Dict[str, Any]]
    timestamp: str

class BattlePredictionRequest(BaseModel):
    """Request model for battle prediction - BEFORE BATTLE"""
    match_id: Optional[str] = None
    gym_leader_name: str
    challenger_name: str
    gym_leader_region: Optional[str] = None
    gym_leader_type: Optional[str] = None
    challenger_region: Optional[str] = None
    team_a: List[Dict[str, Any]]  # Gym Leader team
    team_b: List[Dict[str, Any]]  # Challenger team
    engines_used: Optional[List[str]] = None  # e.g., ["Team Engine", "Challenger Selection Engine"]

class BattlePredictionResponse(BaseModel):
    """Response model for battle prediction - BEFORE BATTLE"""
    match_id: str
    gym_leader_name: str
    challenger_name: str
    gym_leader_region: Optional[str]
    gym_leader_type: Optional[str]
    challenger_region: Optional[str]
    gym_leader_team: List[Dict[str, Any]]
    challenger_team: List[Dict[str, Any]]
    engines_used: List[str]
    predicted_winner: str
    confidence_score: float
    prediction_reason: str
    timestamp: str

class BattleResultRequest(BaseModel):
    """Request model for recording battle result - AFTER BATTLE"""
    match_id: str
    actual_winner: str
    correct: Optional[bool] = None
    replay_link: Optional[str] = None
    screenshot_link: Optional[str] = None
    final_score: Optional[str] = None
    number_of_turns: Optional[int] = None

class BattleResultResponse(BaseModel):
    """Response model for battle result - AFTER BATTLE"""
    match_id: str
    predicted_winner: str
    actual_winner: str
    correct: bool
    replay_link: Optional[str]
    screenshot_link: Optional[str]
    final_score: Optional[str]
    number_of_turns: Optional[int]
    timestamp: str

# ==================== Health & Info Endpoints ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "engines": {
            "team": "ready",
            "challenger": "ready",
            "prediction": "ready"
        }
    }

@app.get("/info")
async def get_info():
    """Get system information"""
    region_map = pokeapi_handler.get_region_generation_map()
    return {
        "specializations": list(GYM_LEADER_SPECIALIZATIONS.keys()),
        "regions": list(region_map.keys()),
        "strategies": ["aggressive", "balanced", "defensive"],
        "difficulties": ["easy", "normal", "hard"]
    }

# ==================== Team Engine Endpoints ====================

@app.post("/api/team/generate", response_model=TeamGenerationResponse)
async def generate_team(request: TeamGenerationRequest):
    """
    Generate a Gym Leader team.
    
    Parameters:
    - region: "Hoenn", "Sinnoh", or "Galar"
    - specialization: Type specialization (e.g., "Fire", "Water", "Psychic")
    - difficulty: "easy", "normal", or "hard"
    """
    try:
        logger.info(f"Generating team for {request.region} with {request.specialization} specialization")
        
        report = team_engine.generate_team(
            region=request.region,
            primary_type=request.specialization,
            difficulty=request.difficulty
        )
        
        # Extract team list from report
        team = report.get('team', [])
        
        # Save to Supabase
        team_data = {
            'region': request.region,
            'type_specialization': request.specialization,
            'generated_team': team,
            'native_region_validation': True,
            'model_used': 'Random Forest',
            'metric_used': {
                'f1_score': report.get('f1_score', 0.0),
                'team_balance_score': report.get('team_balance_score', 0.0),
                'power_score': report.get('power_score', 0.0)
            },
            'f1_score': report.get('f1_score', 0.0),
            'team_balance_score': report.get('team_balance_score', 0.0),
            'power_score': report.get('power_score', 0.0),
            'type_coverage': report.get('type_coverage', {}),
            'stat_balance': report.get('stat_balance', {})
        }
        
        if supabase_client.is_connected():
            supabase_client.save_team_engine_output(team_data)
            
            # Log audit entry
            supabase_client.save_audit_log({
                'action_done': 'Team Generation',
                'affected_table': 'team_engine_output',
                'new_value': team_data
            })
        
        return TeamGenerationResponse(
            team=team,
            specialization=request.specialization,
            region=request.region,
            difficulty=request.difficulty,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"Error generating team: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/team/specializations")
async def get_specializations():
    """Get all available team specializations"""
    return {"specializations": list(GYM_LEADER_SPECIALIZATIONS.keys())}

@app.get("/api/team/regions")
async def get_regions():
    """Get all valid regions for Team Engine (Hoenn, Sinnoh, Galar only)"""
    from config import CHALLENGER_ALLOWED_REGIONS
    return {"regions": sorted(list(CHALLENGER_ALLOWED_REGIONS))}

# ==================== Challenger Engine Endpoints ====================

@app.post("/api/challenger/select", response_model=ChallengerSelectionResponse)
async def select_challenger(request: ChallengerSelectionRequest):
    """
    Select a challenger team that counters the Gym Leader team.
    
    Parameters:
    - gym_leader_team: The Gym Leader team to counter
    - strategy: "aggressive", "balanced", or "defensive"
    - region: Optional region restriction
    """
    try:
        logger.info(f"Selecting challenger team with {request.strategy} strategy")
        
        # Use provided region or default to 'hoenn'
        region = request.region or 'hoenn'
        
        # Get full report from engine
        report = challenger_engine.select_counters_for_team(
            opponent_team=request.gym_leader_team,
            region=region,
            strategy=request.strategy
        )
        
        # Extract team from report
        challenger_team = report.get('team', [])
        
        # Generate counter scores for each challenger Pokemon
        counter_scores = []
        for i, challenger_pokemon in enumerate(challenger_team):
            score = challenger_engine.score_pokemon_against_team(
                challenger_pokemon, 
                request.gym_leader_team
            )
            counter_scores.append({
                'pokemon_name': challenger_pokemon.get('name'),
                'pokemon_native_region': challenger_pokemon.get('native_region', region),
                'counter_score': round(score, 2),
                'types': challenger_pokemon.get('types', []),
                'stats': challenger_pokemon.get('stats', {})
            })
        
        # Generate detailed matchup analysis with advantages
        matchup_analysis_list = []
        for challenger_poke in challenger_team:
            for gym_leader_poke in request.gym_leader_team:
                matchup = {
                    'challenger_pokemon': challenger_poke.get('name'),
                    'gym_leader_pokemon': gym_leader_poke.get('name'),
                    'challenger_types': challenger_poke.get('types', []),
                    'gym_leader_types': gym_leader_poke.get('types', []),
                    'type_advantage': challenger_engine.calculate_type_matchup_score(
                        challenger_poke.get('types', []),
                        gym_leader_poke.get('types', [])
                    ),
                    'stat_advantage': {
                        'challenger_stats': challenger_poke.get('stats', {}),
                        'gym_leader_stats': gym_leader_poke.get('stats', {})
                    }
                }
                matchup_analysis_list.append(matchup)
        
        # Convert to dictionary format for Pydantic model
        matchup_analysis = {
            'matchups': matchup_analysis_list,
            'total_matchups': len(matchup_analysis_list),
            'summary': f"Analyzed {len(matchup_analysis_list)} matchups between challenger and gym leader teams"
        }
        
        # Save to Supabase
        challenger_data = {
            'challenger_region': region,
            'gym_leader_team': request.gym_leader_team,
            'recommended_challenger_team': challenger_team,
            'native_region_validation': True,
            'model_used': 'Rule-Based Scoring with Type Effectiveness and Stat Analysis',
            'counter_score': {score['pokemon_name']: score['counter_score'] for score in counter_scores},
            'strategy': request.strategy,
            'matchup_analysis': matchup_analysis,
            'counter_success_rate': report.get('counter_success_rate', 0.0),
            'win_rate': report.get('win_rate', 0.0)
        }
        
        if supabase_client.is_connected():
            supabase_client.save_challenger_selection_output(challenger_data)
            
            # Log audit entry
            supabase_client.save_audit_log({
                'action_done': 'Challenger Selection',
                'affected_table': 'challenger_selection_output',
                'new_value': challenger_data
            })
        
        return ChallengerSelectionResponse(
            gym_leader_team=request.gym_leader_team,
            challenger_region=region,
            challenger_team=challenger_team,
            strategy=request.strategy,
            model_used="Rule-Based Scoring with Type Effectiveness and Stat Analysis",
            matchup_analysis=matchup_analysis,
            counter_scores=counter_scores,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"Error selecting challenger: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/challenger/strategies")
async def get_strategies():
    """Get all available challenger strategies"""
    return {"strategies": ["aggressive", "balanced", "defensive"]}

@app.get("/api/challenger/regions")
async def get_challenger_regions():
    """Get all valid regions for Challenger Engine (Hoenn, Sinnoh, Galar only)"""
    from config import CHALLENGER_ALLOWED_REGIONS
    return {"regions": sorted(list(CHALLENGER_ALLOWED_REGIONS))}

# ==================== Battle Prediction Endpoints ====================

@app.post("/api/battle/predict", response_model=BattlePredictionResponse)
async def predict_battle(request: BattlePredictionRequest):
    """
    Predict the outcome of a battle BEFORE it starts.
    
    Required Inputs:
    - match_id: Unique identifier for the battle
    - gym_leader_name: Name of Gym Leader
    - challenger_name: Name of challenger
    - gym_leader_region: Gym Leader's region
    - gym_leader_type: Gym Leader's type specialization
    - challenger_region: Challenger's region
    - team_a: Gym Leader's lineup
    - team_b: Challenger's lineup
    - engines_used: Systems used to generate teams
    
    Required Outputs:
    - predicted_winner: Expected winner
    - confidence_score: Confidence (0.0-1.0)
    - prediction_reason: Key factors used
    - timestamp: When prediction was recorded
    """
    try:
        logger.info(f"Predicting battle {request.match_id}: {request.gym_leader_name} vs {request.challenger_name}")
        
        # Generate unique match ID if not provided
        match_id = request.match_id or f"match_{str(uuid.uuid4())[:8]}"
        
        # Predict battle outcome
        prediction = prediction_engine.predict_battle(
            team_a=request.team_a,
            team_b=request.team_b,
            team_a_name=request.gym_leader_name,
            team_b_name=request.challenger_name
        )
        
        # Extract prediction details
        predicted_winner = prediction.get('predicted_winner', 'Undecided')
        confidence_score = prediction.get('confidence', 0.5)
        
        # Generate prediction reason based on factors
        factors = prediction.get('factors', {})
        type_adv = factors.get('type_advantage_factor', 0)
        stats_adv = factors.get('stats_factor', 0)
        speed_adv = factors.get('speed_factor', 0)
        
        reason_parts = []
        if abs(type_adv) > 0.1:
            reason_parts.append(f"Type advantage: {type_adv:+.2f}")
        if abs(stats_adv) > 0.1:
            reason_parts.append(f"Stats advantage: {stats_adv:+.2f}")
        if abs(speed_adv) > 0.1:
            reason_parts.append(f"Speed advantage: {speed_adv:+.2f}")
        
        prediction_reason = "; ".join(reason_parts) if reason_parts else "Balanced matchup"
        
        # Store prediction for later comparison
        prediction_engine.store_prediction(
            match_id=match_id,
            gym_leader_name=request.gym_leader_name,
            challenger_name=request.challenger_name,
            predicted_winner=predicted_winner,
            confidence=confidence_score,
            prediction_report=prediction
        )
        
        # Save to Supabase
        prediction_data = {
            'match_id': match_id,
            'gym_leader': request.gym_leader_name,
            'challenger': request.challenger_name,
            'gym_leader_region': request.gym_leader_region,
            'gym_leader_type': request.gym_leader_type,
            'challenger_region': request.challenger_region,
            'gym_leader_team': request.team_a,
            'challenger_team': request.team_b,
            'predicted_winner': predicted_winner,
            'confidence_score': confidence_score,
            'prediction_reason': prediction_reason,
            'engines_used': request.engines_used or ["Team Engine", "Challenger Selection Engine"],
            'matchup_matrix': prediction.get('matchup_matrix', {}),
            'factor_analysis': factors
        }
        
        if supabase_client.is_connected():
            supabase_client.save_prediction(prediction_data)
            
            # Log audit entry
            supabase_client.save_audit_log({
                'action_done': 'Battle Prediction',
                'affected_table': 'predictions',
                'affected_record': match_id,
                'new_value': prediction_data
            })
        
        return BattlePredictionResponse(
            match_id=match_id,
            gym_leader_name=request.gym_leader_name,
            challenger_name=request.challenger_name,
            gym_leader_region=request.gym_leader_region,
            gym_leader_type=request.gym_leader_type,
            challenger_region=request.challenger_region,
            gym_leader_team=request.team_a,
            challenger_team=request.team_b,
            engines_used=request.engines_used or ["Team Engine", "Challenger Selection Engine"],
            predicted_winner=predicted_winner,
            confidence_score=round(confidence_score, 3),
            prediction_reason=prediction_reason,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"Error predicting battle: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/battle/result", response_model=BattleResultResponse)
async def record_battle_result(request: BattleResultRequest):
    """
    Record actual battle result AFTER battle ends.
    
    Required Inputs:
    - match_id: Unique identifier for the battle
    - actual_winner: Winner based on Pokémon Showdown result
    - replay_link: Pokémon Showdown replay or battle log
    - screenshot_link: Supporting proof
    - final_score: Example: 2-0, 1-0, etc.
    - number_of_turns: Battle length
    
    Required Outputs:
    - actual_winner: Winner based on result
    - correct: Whether prediction matched result
    - All input fields returned
    - timestamp: When result was recorded
    """
    try:
        logger.info(f"Recording battle result for {request.match_id}: {request.actual_winner} won")
        
        # Get stored prediction
        stored_prediction = prediction_engine.get_prediction(request.match_id)
        if not stored_prediction:
            raise ValueError(f"No prediction found for match {request.match_id}")
        
        # Determine if prediction was correct
        predicted_winner = stored_prediction['predicted_winner']
        is_correct = predicted_winner.lower() == request.actual_winner.lower()
        
        # Record the outcome
        prediction_engine.record_battle_outcome(
            match_id=request.match_id,
            actual_winner=request.actual_winner,
            is_correct=is_correct,
            replay_link=request.replay_link,
            screenshot_link=request.screenshot_link,
            final_score=request.final_score,
            number_of_turns=request.number_of_turns
        )
        
        # Save to Supabase - Ground Truth
        ground_truth_data = {
            'match_id': request.match_id,
            'actual_winner': request.actual_winner,
            'correct_prediction': is_correct,
            'final_score': request.final_score,
            'number_of_turns': request.number_of_turns,
            'replay_link': request.replay_link,
            'screenshot_or_photo_link': request.screenshot_link
        }
        
        if supabase_client.is_connected():
            supabase_client.save_ground_truth(ground_truth_data)
            
            # Update confusion matrix
            all_predictions = supabase_client.get_all_predictions()
            all_ground_truths = supabase_client.get_all_ground_truth()
            
            if all_ground_truths:
                correct = sum(1 for gt in all_ground_truths if gt.get('correct_prediction'))
                total = len(all_ground_truths)
                
                # Calculate metrics
                true_positives = sum(1 for gt in all_ground_truths if gt.get('correct_prediction') and gt.get('actual_winner') == 'Gym Leader')
                true_negatives = sum(1 for gt in all_ground_truths if gt.get('correct_prediction') and gt.get('actual_winner') == 'Challenger')
                false_positives = sum(1 for gt in all_ground_truths if not gt.get('correct_prediction') and gt.get('actual_winner') == 'Challenger')
                false_negatives = sum(1 for gt in all_ground_truths if not gt.get('correct_prediction') and gt.get('actual_winner') == 'Gym Leader')
                
                accuracy = correct / total if total > 0 else 0
                precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
                recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
                f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
                
                confusion_matrix_data = {
                    'total_predictions': len(all_predictions),
                    'true_positives': true_positives,
                    'true_negatives': true_negatives,
                    'false_positives': false_positives,
                    'false_negatives': false_negatives,
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1_score': f1_score
                }
                
                supabase_client.save_confusion_matrix(confusion_matrix_data)
            
            # Save battle log
            battle_log_data = {
                'match_id': request.match_id,
                'battle_status': 'completed',
                'notes': f"Prediction: {predicted_winner}, Actual: {request.actual_winner}, Correct: {is_correct}"
            }
            supabase_client.save_battle_log(battle_log_data)
            
            # Log audit entry
            supabase_client.save_audit_log({
                'action_done': 'Battle Result Recording',
                'affected_table': 'ground_truth',
                'affected_record': request.match_id,
                'old_value': {'predicted_winner': predicted_winner},
                'new_value': ground_truth_data
            })
        
        return BattleResultResponse(
            match_id=request.match_id,
            predicted_winner=predicted_winner,
            actual_winner=request.actual_winner,
            correct=is_correct,
            replay_link=request.replay_link,
            screenshot_link=request.screenshot_link,
            final_score=request.final_score,
            number_of_turns=request.number_of_turns,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"Error recording battle result: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/battle/metrics")
async def get_battle_metrics():
    """
    Get model performance metrics.
    
    Returns:
    - accuracy: Overall prediction accuracy
    - confusion_matrix: True/False positives/negatives
    - f1_score: Balance between precision and recall
    - total_battles: Total battles recorded
    """
    try:
        # Try to get metrics from Supabase first
        if supabase_client.is_connected():
            latest_matrix = supabase_client.get_latest_confusion_matrix()
            if latest_matrix:
                return {
                    "accuracy": latest_matrix.get('accuracy', 0.0),
                    "f1_score": latest_matrix.get('f1_score', 0.0),
                    "precision": latest_matrix.get('precision', 0.0),
                    "recall": latest_matrix.get('recall', 0.0),
                    "confusion_matrix": {
                        "true_positives": latest_matrix.get('true_positives', 0),
                        "true_negatives": latest_matrix.get('true_negatives', 0),
                        "false_positives": latest_matrix.get('false_positives', 0),
                        "false_negatives": latest_matrix.get('false_negatives', 0)
                    },
                    "total_battles": latest_matrix.get('total_predictions', 0),
                    "true_positives": latest_matrix.get('true_positives', 0),
                    "true_negatives": latest_matrix.get('true_negatives', 0),
                    "false_positives": latest_matrix.get('false_positives', 0),
                    "false_negatives": latest_matrix.get('false_negatives', 0),
                    "timestamp": datetime.now().isoformat()
                }
        
        # Fallback to local prediction engine metrics
        metrics = prediction_engine.get_model_metrics()
        return {
            "accuracy": metrics.get('accuracy', 0.0),
            "f1_score": metrics.get('f1_score', 0.0),
            "confusion_matrix": metrics.get('confusion_matrix'),
            "total_battles": metrics.get('total_battles', 0),
            "true_positives": metrics.get('true_positives', 0),
            "true_negatives": metrics.get('true_negatives', 0),
            "false_positives": metrics.get('false_positives', 0),
            "false_negatives": metrics.get('false_negatives', 0),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting metrics: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

# ==================== Error Handlers ====================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return {
        "detail": "Internal server error",
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
