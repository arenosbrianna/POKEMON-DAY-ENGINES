"""
Battle Analytics & Logging System - Records predictions and actual battle results.
Generates analytics and confusion matrix for model evaluation.
"""

import json
import os
import logging
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class BattleLogger:
    """Logs battle predictions and results to JSON files."""
    
    def __init__(self, log_dir: str = "battle_logs"):
        self.log_dir = log_dir
        self.predictions_file = os.path.join(log_dir, "predictions.json")
        self.results_file = os.path.join(log_dir, "results.json")
        self.analytics_file = os.path.join(log_dir, "analytics.json")
        
        self._ensure_log_dir()
        self._ensure_log_files()
    
    def _ensure_log_dir(self):
        """Create log directory if it doesn't exist."""
        Path(self.log_dir).mkdir(exist_ok=True)
    
    def _ensure_log_files(self):
        """Create log files if they don't exist."""
        for file_path in [self.predictions_file, self.results_file]:
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    json.dump([], f, indent=2)
    
    def record_prediction(self, prediction: Dict) -> bool:
        """Record a battle prediction."""
        try:
            predictions = self._load_json(self.predictions_file) or []
            predictions.append({
                'id': len(predictions) + 1,
                'prediction': prediction,
                'recorded_at': datetime.now().isoformat()
            })
            self._save_json(self.predictions_file, predictions)
            logger.info(f"Recorded prediction: {prediction['team_a_name']} vs {prediction['team_b_name']}")
            return True
        except Exception as e:
            logger.error(f"Error recording prediction: {e}")
            return False
    
    def record_battle_result(self, battle_id: int, actual_winner: str, 
                            gym_team_name: str, challenger_team_name: str,
                            battle_log: Optional[Dict] = None) -> bool:
        """Record actual battle result."""
        try:
            results = self._load_json(self.results_file) or []
            result_entry = {
                'id': battle_id,
                'actual_winner': actual_winner,
                'gym_team': gym_team_name,
                'challenger_team': challenger_team_name,
                'battle_log': battle_log,
                'recorded_at': datetime.now().isoformat()
            }
            results.append(result_entry)
            self._save_json(self.results_file, results)
            logger.info(f"Recorded battle result: {actual_winner} won")
            return True
        except Exception as e:
            logger.error(f"Error recording battle result: {e}")
            return False
    
    @staticmethod
    def _load_json(file_path: str) -> Optional[List]:
        """Load JSON from file."""
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading JSON: {e}")
            return None
    
    @staticmethod
    def _save_json(file_path: str, data: List):
        """Save JSON to file."""
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)


class BattleAnalytics:
    """Analyzes prediction accuracy and generates metrics."""
    
    def __init__(self, logger: BattleLogger):
        self.logger = logger
    
    def generate_confusion_matrix(self) -> Dict:
        """
        Generate confusion matrix for predictions vs actual results.
        Returns TP, TN, FP, FN counts and derived metrics.
        """
        predictions = self.logger._load_json(self.logger.predictions_file) or []
        results = self.logger._load_json(self.logger.results_file) or []
        
        tp = 0  # True Positive - predicted Team A wins, Team A won
        tn = 0  # True Negative - predicted Team B wins, Team B won
        fp = 0  # False Positive - predicted Team A wins, Team B won
        fn = 0  # False Negative - predicted Team B wins, Team A won
        
        for i, result in enumerate(results):
            if i >= len(predictions):
                break
            
            pred_entry = predictions[i]
            prediction = pred_entry['prediction']
            
            predicted_winner = prediction['predicted_winner']
            actual_winner = result['actual_winner']
            
            # Determine if prediction was correct
            if predicted_winner == actual_winner:
                if actual_winner == prediction['team_a_name']:
                    tp += 1
                else:
                    tn += 1
            else:
                if predicted_winner == prediction['team_a_name']:
                    fp += 1
                else:
                    fn += 1
        
        # Calculate metrics
        total = tp + tn + fp + fn
        accuracy = (tp + tn) / total if total > 0 else 0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'confusion_matrix': {
                'true_positives': tp,
                'true_negatives': tn,
                'false_positives': fp,
                'false_negatives': fn,
                'total_predictions': total
            },
            'metrics': {
                'accuracy': round(accuracy, 3),
                'precision': round(precision, 3),
                'recall': round(recall, 3),
                'f1_score': round(f1_score, 3)
            }
        }
    
    def generate_statistics(self) -> Dict:
        """Generate overall statistics about predictions and battles."""
        predictions = self.logger._load_json(self.logger.predictions_file) or []
        results = self.logger._load_json(self.logger.results_file) or []
        
        stats = {
            'total_predictions': len(predictions),
            'total_battles_completed': len(results),
            'pending_battles': len(predictions) - len(results),
            'average_confidence': 0.0,
            'confidence_distribution': {}
        }
        
        if predictions:
            confidences = []
            for pred_entry in predictions:
                confidence = pred_entry['prediction'].get('confidence', 0.5)
                confidences.append(confidence)
                
                # Confidence bracket
                bracket = f"{int(confidence*100)//10}0-{int(confidence*100)//10+1}0%"
                stats['confidence_distribution'][bracket] = stats['confidence_distribution'].get(bracket, 0) + 1
            
            stats['average_confidence'] = round(sum(confidences) / len(confidences), 3)
        
        return stats
    
    def generate_report(self) -> Dict:
        """Generate comprehensive analytics report."""
        confusion = self.generate_confusion_matrix()
        statistics = self.generate_statistics()
        
        return {
            'generated_at': datetime.now().isoformat(),
            'summary': statistics,
            'confusion_matrix': confusion['confusion_matrix'],
            'metrics': confusion['metrics']
        }
    
    def collect_engine_metrics(self, prediction_engine=None, team_engine=None, 
                              challenger_engine=None) -> Dict:
        """
        Collect metrics from all three engines.
        
        Returns:
            Dictionary with metrics from Prediction, Team, and Challenger engines
        """
        metrics = {
            'prediction_engine': {},
            'team_engine': {},
            'challenger_engine': {},
            'generated_at': datetime.now().isoformat()
        }
        
        # Prediction Engine metrics
        if prediction_engine and hasattr(prediction_engine, 'get_model_metrics'):
            metrics['prediction_engine'] = prediction_engine.get_model_metrics()
        
        # Team Engine metrics (if model available)
        if team_engine:
            metrics['team_engine'] = {
                'model_trained': getattr(team_engine, 'model_trained', False),
                'silhouette_scores': getattr(team_engine, 'silhouette_scores', {})
            }
        
        # Challenger Engine metrics
        if challenger_engine and hasattr(challenger_engine, 'get_metrics'):
            metrics['challenger_engine'] = challenger_engine.get_metrics()
        
        return metrics
    
    def save_report(self, filename: str = "analytics_report.json") -> bool:
        """Save analytics report to file."""
        try:
            report = self.generate_report()
            report_path = os.path.join(self.logger.log_dir, filename)
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            logger.info(f"Saved analytics report to {report_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            return False


class BattleRecorder:
    """Records detailed battle logs from Pokemon Showdown."""
    
    def __init__(self, logger: BattleLogger):
        self.logger = logger
        self.battle_details_dir = os.path.join(logger.log_dir, "battle_details")
        Path(self.battle_details_dir).mkdir(exist_ok=True)
    
    def record_battle_details(self, battle_id: int, gym_team: str, challenger_team: str,
                             winner: str, replay_link: str, screenshot_path: Optional[str] = None) -> bool:
        """Record detailed battle information."""
        try:
            battle_detail = {
                'battle_id': battle_id,
                'gym_team': gym_team,
                'challenger_team': challenger_team,
                'winner': winner,
                'replay_link': replay_link,
                'screenshot_path': screenshot_path,
                'recorded_at': datetime.now().isoformat()
            }
            
            detail_file = os.path.join(self.battle_details_dir, f"battle_{battle_id}.json")
            with open(detail_file, 'w') as f:
                json.dump(battle_detail, f, indent=2)
            
            logger.info(f"Recorded battle details for battle {battle_id}")
            return True
        except Exception as e:
            logger.error(f"Error recording battle details: {e}")
            return False
    
    def get_all_battles(self) -> List[Dict]:
        """Get all recorded battle details."""
        battles = []
        for filename in os.listdir(self.battle_details_dir):
            if filename.startswith("battle_") and filename.endswith(".json"):
                file_path = os.path.join(self.battle_details_dir, filename)
                with open(file_path, 'r') as f:
                    battles.append(json.load(f))
        return sorted(battles, key=lambda x: x['battle_id'])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    logger = BattleLogger()
    analytics = BattleAnalytics(logger)
    
    # Example: Record some dummy predictions and results
    sample_prediction = {
        'team_a_name': 'Gym Leader Fire',
        'team_b_name': 'Challenger Grass',
        'predicted_winner': 'Gym Leader Fire',
        'confidence': 0.75,
        'prediction_score': 0.75
    }
    
    logger.record_prediction(sample_prediction)
    logger.record_battle_result(1, 'Gym Leader Fire', 'Gym Leader Fire', 'Challenger Grass')
    
    # Generate and print analytics
    report = analytics.generate_report()
    print("\n=== Analytics Report ===")
    print(json.dumps(report, indent=2))
