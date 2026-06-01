"""
Battle Prediction Engine - Predicts battle outcomes between two Pokemon teams.
Uses Logistic Regression with type matchups, stats, and team composition analysis.
Provides Accuracy, Confusion Matrix, and F1-Score metrics.
"""

import logging
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, accuracy_score
from pokeapi_handler import PokeAPIHandler
from battle_restrictions import TeamCompositionValidator

logger = logging.getLogger(__name__)


class BattlePredictionEngine:
    """
    Predicts battle winners and provides confidence scores.
    Analyzes team matchups, stat distributions, and type coverage.
    """
    
    def __init__(self, api_handler: Optional[PokeAPIHandler] = None):
        self.api_handler = api_handler or PokeAPIHandler(use_cache=True)
        self.validator = TeamCompositionValidator()
        self.prediction_history = []
        self.battle_history = []  # Track actual battle results
        self.stored_predictions = {}  # Store predictions by match_id
        self._type_effectiveness = None  # Lazy-loaded from PokéAPI
        self.logistic_model = LogisticRegression(random_state=42)
        self.model_trained = False
        
        # Initialize metrics
        self.metrics = {
            'accuracy': 0.0,
            'f1_score': 0.0,
            'confusion_matrix': None,
            'predictions': [],
            'actuals': []
        }
    
    def get_type_effectiveness(self) -> Dict:
        """Get type effectiveness data from PokeAPI (dynamically loaded)"""
        if self._type_effectiveness is None:
            self._type_effectiveness = self.api_handler.get_type_effectiveness()
        return self._type_effectiveness
    
    def calculate_pokemon_matchup_score(self, attacker: Dict, defender: Dict) -> float:
        """
        Calculate how well an attacker matches up against a defender.
        Returns score from -10 to +10 (positive = advantage for attacker).
        """
        score = 0.0
        type_effectiveness = self.get_type_effectiveness()
        attacker_types = [t.lower() for t in attacker.get('types', [])]
        defender_types = [t.lower() for t in defender.get('types', [])]
        
        # Type advantage
        for att_type in attacker_types:
            type_info = type_effectiveness.get(att_type, {})
            
            # Check super effectiveness
            for def_type in defender_types:
                if def_type in type_info.get('weak_to', []):
                    score += 2.5
                # Check resistance
                elif def_type in type_info.get('resistant_to', []):
                    score += 0.5
            
            # Check if vulnerable to defender types
            for def_type in defender_types:
                def_type_info = type_effectiveness.get(def_type, {})
                if att_type in def_type_info.get('weak_to', []):
                    score -= 2.0
        
        # Stat comparison
        attacker_stats = attacker.get('stats', {})
        defender_stats = defender.get('stats', {})
        
        att_total = sum(attacker_stats.values())
        def_total = sum(defender_stats.values())
        
        # Normalize stat advantage (max ±2 points)
        stat_ratio = (att_total - def_total) / max(att_total, def_total)
        score += stat_ratio * 2
        
        # Speed advantage (important for going first)
        speed_diff = attacker_stats.get('speed', 50) - defender_stats.get('speed', 50)
        if speed_diff > 20:
            score += 1.0
        elif speed_diff < -20:
            score -= 1.0
        
        return min(10.0, max(-10.0, score))
    
    def calculate_1v1_win_probability(self, pokemon1: Dict, pokemon2: Dict) -> float:
        """
        Calculate probability of pokemon1 winning against pokemon2 in a 1v1 battle.
        Returns probability from 0.0 to 1.0.
        """
        matchup_score = self.calculate_pokemon_matchup_score(pokemon1, pokemon2)
        
        # Convert matchup score to probability
        # Score of 10 = ~90% win chance, -10 = ~10% win chance
        win_probability = 0.5 + (matchup_score / 20.0)
        
        return max(0.0, min(1.0, win_probability))
    
    def calculate_team_strength(self, team: List[Dict]) -> Dict:
        """
        Calculate overall strength metrics for a team.
        """
        if not team:
            return {
                'average_stats': 0,
                'type_coverage': [],
                'coverage_score': 0,
                'average_speed': 0,
                'average_bulk': 0
            }
        
        # Average stats
        total_stats = 0
        total_speed = 0
        total_bulk = 0
        
        for pokemon in team:
            stats = pokemon.get('stats', {})
            total_stats += sum(stats.values())
            total_speed += stats.get('speed', 0)
            total_bulk += stats.get('defense', 0) + stats.get('sp_def', 0)
        
        avg_stats = total_stats / len(team)
        avg_speed = total_speed / len(team)
        avg_bulk = total_bulk / len(team)
        
        # Type coverage
        all_types = []
        for pokemon in team:
            all_types.extend(pokemon.get('types', []))
        
        unique_types = list(set(all_types))
        coverage_score = len(unique_types) * 10  # 10 points per unique type
        
        return {
            'average_stats': round(avg_stats, 2),
            'average_speed': round(avg_speed, 2),
            'average_bulk': round(avg_bulk, 2),
            'type_coverage': unique_types,
            'coverage_score': coverage_score,
            'power_score': self.validator.calculate_team_power_score(team)
        }
    
    def predict_battle(self, team_a: List[Dict], team_b: List[Dict],
                      team_a_name: str = "Team A", team_b_name: str = "Team B") -> Dict:
        """
        Predict the winner of a battle between two teams.
        
        Args:
            team_a: First team (Gym Leader)
            team_b: Second team (Challenger)
            team_a_name: Name for team A
            team_b_name: Name for team B
        
        Returns:
            Prediction report with probabilities and analysis
        """
        logger.info(f"Predicting battle: {team_a_name} vs {team_b_name}...")
        
        # Validate teams
        if not team_a or not team_b:
            return {'error': 'One or both teams are empty'}
        
        # Calculate team strengths
        strength_a = self.calculate_team_strength(team_a)
        strength_b = self.calculate_team_strength(team_b)
        
        # Calculate matchup matrix
        matchup_matrix = []
        team_a_advantage = 0.0
        
        for pokemon_a in team_a:
            row = []
            for pokemon_b in team_b:
                score = self.calculate_pokemon_matchup_score(pokemon_a, pokemon_b)
                win_prob = self.calculate_1v1_win_probability(pokemon_a, pokemon_b)
                row.append({
                    'pokemon_a': pokemon_a['name'],
                    'pokemon_b': pokemon_b['name'],
                    'matchup_score': round(score, 2),
                    'win_probability': round(win_prob, 3)
                })
                team_a_advantage += win_prob
            matchup_matrix.append(row)
        
        # Normalize advantage (average win rate)
        total_matchups = len(team_a) * len(team_b)
        team_a_avg_win_rate = team_a_advantage / total_matchups if total_matchups > 0 else 0.5
        
        # Calculate predicted winner using multiple factors
        prediction_score = 0.0
        
        # 1. Type advantage (40%)
        type_advantage = team_a_avg_win_rate
        prediction_score += type_advantage * 0.4
        
        # 2. Stats comparison (35%)
        stats_factor = (strength_a['power_score'] - strength_b['power_score']) / 200.0
        stats_factor = max(-0.5, min(0.5, stats_factor))  # Normalize to ±0.5
        prediction_score += (0.5 + stats_factor) * 0.35
        
        # 3. Speed advantage (15%)
        speed_factor = (strength_a['average_speed'] - strength_b['average_speed']) / 100.0
        speed_factor = max(-0.25, min(0.25, speed_factor))
        prediction_score += (0.5 + speed_factor) * 0.15
        
        # 4. Type coverage diversity (10%)
        coverage_factor = (len(strength_a['type_coverage']) - len(strength_b['type_coverage'])) / 17.0
        coverage_factor = max(-0.25, min(0.25, coverage_factor))
        prediction_score += (0.5 + coverage_factor) * 0.10
        
        # Determine winner
        prediction_score = max(0.0, min(1.0, prediction_score))
        
        if prediction_score > 0.55:
            predicted_winner = team_a_name
            confidence = prediction_score
        elif prediction_score < 0.45:
            predicted_winner = team_b_name
            confidence = 1.0 - prediction_score
        else:
            predicted_winner = "Undecided"
            confidence = 0.5
        
        # Generate prediction report
        report = {
            'timestamp': datetime.now().isoformat(),
            'team_a_name': team_a_name,
            'team_b_name': team_b_name,
            'team_a_size': len(team_a),
            'team_b_size': len(team_b),
            'predicted_winner': predicted_winner,
            'confidence': round(confidence, 3),
            'prediction_score': round(prediction_score, 3),
            'team_a_win_probability': round(prediction_score, 3),
            'team_b_win_probability': round(1.0 - prediction_score, 3),
            'strength_analysis': {
                'team_a': strength_a,
                'team_b': strength_b
            },
            'detailed_matchups': matchup_matrix,
            'factors': {
                'type_advantage_weight': 0.4,
                'stats_weight': 0.35,
                'speed_weight': 0.15,
                'coverage_weight': 0.10,
                'type_advantage_factor': round(type_advantage, 3),
                'stats_factor': round(stats_factor, 3),
                'speed_factor': round(speed_factor, 3),
            }
        }
        
        # Store in history
        self.prediction_history.append(report)
        
        logger.info(f"Prediction: {predicted_winner} wins with {confidence*100:.1f}% confidence")
        return report
    
    def get_prediction_history(self) -> List[Dict]:
        """Get all predictions made so far."""
        return self.prediction_history.copy()
    
    def clear_history(self):
        """Clear prediction history."""
        self.prediction_history = []
        logger.info("Cleared prediction history")
    
    def extract_features_for_model(self, team_a: List[Dict], team_b: List[Dict]) -> np.ndarray:
        """
        Extract features for Logistic Regression model.
        Features: [type_advantage, stats_advantage, speed_advantage, coverage_advantage]
        """
        strength_a = self.calculate_team_strength(team_a)
        strength_b = self.calculate_team_strength(team_b)
        
        # Calculate matchups for type advantage
        team_a_advantage = 0.0
        for pokemon_a in team_a:
            for pokemon_b in team_b:
                win_prob = self.calculate_1v1_win_probability(pokemon_a, pokemon_b)
                team_a_advantage += win_prob
        
        total_matchups = len(team_a) * len(team_b)
        type_advantage = team_a_advantage / total_matchups if total_matchups > 0 else 0.5
        
        # Stats advantage (normalized)
        stats_advantage = (strength_a['power_score'] - strength_b['power_score']) / 200.0
        stats_advantage = max(-0.5, min(0.5, stats_advantage))
        
        # Speed advantage (normalized)
        speed_advantage = (strength_a['average_speed'] - strength_b['average_speed']) / 100.0
        speed_advantage = max(-0.25, min(0.25, speed_advantage))
        
        # Coverage advantage (normalized)
        coverage_advantage = (len(strength_a['type_coverage']) - len(strength_b['type_coverage'])) / 17.0
        coverage_advantage = max(-0.25, min(0.25, coverage_advantage))
        
        return np.array([[type_advantage, stats_advantage, speed_advantage, coverage_advantage]])
    
    def train_logistic_model(self):
        """
        Train Logistic Regression model on historical battle data.
        Should be called after recording multiple battle results.
        """
        if len(self.metrics['actuals']) < 2:
            logger.warning("Insufficient battle history for model training")
            return False
        
        try:
            # Prepare training data
            X = np.array(self.metrics['predictions'])
            y = np.array(self.metrics['actuals'])
            
            # Train model
            self.logistic_model.fit(X, y)
            self.model_trained = True
            
            # Calculate metrics
            predictions = self.logistic_model.predict(X)
            self.metrics['accuracy'] = accuracy_score(y, predictions)
            self.metrics['f1_score'] = f1_score(y, predictions, zero_division=0)
            self.metrics['confusion_matrix'] = confusion_matrix(y, predictions).tolist()
            
            logger.info(f"Model trained. Accuracy: {self.metrics['accuracy']:.3f}, F1-Score: {self.metrics['f1_score']:.3f}")
            return True
        except Exception as e:
            logger.error(f"Error training logistic model: {e}")
            return False
    
    def predict_with_logistic_regression(self, team_a: List[Dict], team_b: List[Dict]) -> Tuple[str, float]:
        """
        Use trained Logistic Regression model for prediction.
        Returns: (predicted_winner, confidence_score)
        """
        if not self.model_trained:
            logger.warning("Model not trained. Using rule-based prediction.")
            return None, None
        
        try:
            features = self.extract_features_for_model(team_a, team_b)
            prediction = self.logistic_model.predict(features)[0]
            confidence = self.logistic_model.predict_proba(features)[0].max()
            
            predicted_winner = "Team A" if prediction == 1 else "Team B"
            return predicted_winner, confidence
        except Exception as e:
            logger.error(f"Error in logistic regression prediction: {e}")
            return None, None
    
    def record_battle_outcome(self, prediction_report: Dict, actual_winner: str, 
                             team_a_name: str, team_b_name: str) -> bool:
        """
        Record actual battle outcome and update metrics.
        """
        try:
            # Convert outcome to binary (1 = team_a wins, 0 = team_b wins)
            actual = 1 if actual_winner.lower() == team_a_name.lower() else 0
            predicted = 1 if prediction_report['predicted_winner'].lower() == team_a_name.lower() else 0
            
            # Store for model training
            self.metrics['predictions'].append([prediction_report['team_a_win_probability']])
            self.metrics['actuals'].append(actual)
            
            # Store battle history
            self.battle_history.append({
                'timestamp': datetime.now().isoformat(),
                'team_a': team_a_name,
                'team_b': team_b_name,
                'predicted_winner': prediction_report['predicted_winner'],
                'actual_winner': actual_winner,
                'correct': actual == predicted
            })
            
            logger.info(f"Recorded outcome: {actual_winner} won. Prediction was {'correct' if actual == predicted else 'incorrect'}")
            return True
        except Exception as e:
            logger.error(f"Error recording battle outcome: {e}")
            return False
    
    def get_model_metrics(self) -> Dict:
        """
        Get current model performance metrics.
        Returns: {accuracy, f1_score, confusion_matrix, total_battles}
        """
        total_battles = len(self.metrics['actuals'])
        if total_battles > 0 and self.model_trained:
            return {
                'accuracy': round(self.metrics['accuracy'], 3),
                'f1_score': round(self.metrics['f1_score'], 3),
                'confusion_matrix': self.metrics['confusion_matrix'],
                'total_battles': total_battles,
                'true_positives': self.metrics['confusion_matrix'][1][1] if self.metrics['confusion_matrix'] else 0,
                'true_negatives': self.metrics['confusion_matrix'][0][0] if self.metrics['confusion_matrix'] else 0,
                'false_positives': self.metrics['confusion_matrix'][0][1] if self.metrics['confusion_matrix'] else 0,
                'false_negatives': self.metrics['confusion_matrix'][1][0] if self.metrics['confusion_matrix'] else 0
            }
        else:
            return {
                'accuracy': 0.0,
                'f1_score': 0.0,
                'confusion_matrix': None,
                'total_battles': total_battles,
                'status': 'Insufficient data for training' if total_battles < 2 else 'Not trained'
            }
    
    def store_prediction(self, match_id: str, gym_leader_name: str, challenger_name: str,
                        predicted_winner: str, confidence: float, prediction_report: Dict) -> bool:
        """
        Store a prediction before battle starts.
        """
        try:
            self.stored_predictions[match_id] = {
                'match_id': match_id,
                'gym_leader_name': gym_leader_name,
                'challenger_name': challenger_name,
                'predicted_winner': predicted_winner,
                'confidence': confidence,
                'prediction_report': prediction_report,
                'prediction_timestamp': datetime.now().isoformat()
            }
            logger.info(f"Stored prediction for match {match_id}")
            return True
        except Exception as e:
            logger.error(f"Error storing prediction: {e}")
            return False
    
    def get_prediction(self, match_id: str) -> Optional[Dict]:
        """
        Retrieve a stored prediction by match ID.
        """
        return self.stored_predictions.get(match_id)
    
    def record_battle_outcome(self, match_id: str, actual_winner: str, is_correct: bool,
                             replay_link: Optional[str] = None,
                             screenshot_link: Optional[str] = None,
                             final_score: Optional[str] = None,
                             number_of_turns: Optional[int] = None) -> bool:
        """
        Record actual battle outcome after battle ends.
        """
        try:
            stored_pred = self.stored_predictions.get(match_id)
            if not stored_pred:
                logger.error(f"No prediction found for match {match_id}")
                return False
            
            # Store battle result
            battle_result = {
                'match_id': match_id,
                'gym_leader_name': stored_pred['gym_leader_name'],
                'challenger_name': stored_pred['challenger_name'],
                'predicted_winner': stored_pred['predicted_winner'],
                'actual_winner': actual_winner,
                'correct': is_correct,
                'replay_link': replay_link,
                'screenshot_link': screenshot_link,
                'final_score': final_score,
                'number_of_turns': number_of_turns,
                'result_timestamp': datetime.now().isoformat()
            }
            
            self.battle_history.append(battle_result)
            
            # Update metrics
            self.metrics['predictions'].append([stored_pred['confidence']])
            self.metrics['actuals'].append(1 if is_correct else 0)
            
            # Retrain model if we have enough data
            if len(self.metrics['actuals']) >= 2:
                self.train_logistic_model()
            
            logger.info(f"Recorded battle outcome for {match_id}: {actual_winner} won. Prediction was {'correct' if is_correct else 'incorrect'}")
            return True
        except Exception as e:
            logger.error(f"Error recording battle outcome: {e}")
            return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    from team_engine import TeamEngine
    from challenger_engine import ChallengerSelectionEngine
    
    team_gen = TeamEngine()
    challenger_gen = ChallengerSelectionEngine()
    predictor = BattlePredictionEngine()
    
    # Generate two teams
    gym_report = team_gen.generate_team('kanto', 'fire', difficulty='normal')
    gym_team = gym_report['team']
    
    challenger_report = challenger_gen.select_counters_for_team(gym_team, 'johto')
    challenger_team = challenger_report['team']
    
    # Predict battle
    prediction = predictor.predict_battle(gym_team, challenger_team, "Gym Leader", "Challenger")
    
    print(f"\n=== Battle Prediction ===")
    print(f"Match: {prediction['team_a_name']} vs {prediction['team_b_name']}")
    print(f"Predicted Winner: {prediction['predicted_winner']}")
    print(f"Confidence: {prediction['confidence']*100:.1f}%")
    print(f"Team A Win Rate: {prediction['team_a_win_probability']*100:.1f}%")
    print(f"Team B Win Rate: {prediction['team_b_win_probability']*100:.1f}%")
