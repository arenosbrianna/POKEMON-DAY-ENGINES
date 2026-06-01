"""
Supabase Database Client for Pokemon Engines
Handles all database operations for the system
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

try:
    from supabase import create_client, Client
except ImportError:
    print("Warning: supabase package not installed. Install with: pip install supabase")
    Client = None

logger = logging.getLogger(__name__)

class SupabaseClient:
    """Supabase database client for Pokemon Engines"""
    
    def __init__(self):
        """Initialize Supabase client"""
        self.url = os.getenv('SUPABASE_URL', 'https://kjzmqbpvrsaihbcjvklt.supabase.co')
        self.key = os.getenv('SUPABASE_KEY', 'sb_publishable_rUUHVb9556zto4sGhcGtug_9OfMAXgS')
        
        if Client is None:
            logger.warning("Supabase client not available. Install with: pip install supabase")
            self.client = None
        else:
            try:
                self.client = create_client(self.url, self.key)
                logger.info("Supabase client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Supabase client: {e}")
                self.client = None
    
    def is_connected(self) -> bool:
        """Check if connected to Supabase"""
        return self.client is not None
    
    # ==================== Pokemon Data ====================
    
    def save_pokemon_data(self, pokemon_data: Dict[str, Any]) -> bool:
        """Save Pokemon data to database"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            self.client.table('pokemon_data').insert(pokemon_data).execute()
            logger.info(f"Saved Pokemon data: {pokemon_data.get('pokemon_name')}")
            return True
        except Exception as e:
            logger.error(f"Failed to save Pokemon data: {e}")
            return False
    
    def get_pokemon_by_region(self, region: str) -> List[Dict]:
        """Get all Pokemon from a specific region"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return []
        
        try:
            response = self.client.table('pokemon_data').select('*').eq('native_region', region).execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get Pokemon by region: {e}")
            return []
    
    # ==================== Team Engine Output ====================
    
    def save_team_engine_output(self, team_data: Dict[str, Any]) -> bool:
        """Save Team Engine output to database"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            # Ensure JSONB fields are properly formatted
            if 'generated_team' in team_data and isinstance(team_data['generated_team'], list):
                team_data['generated_team'] = json.dumps(team_data['generated_team'])
            if 'metric_used' in team_data and isinstance(team_data['metric_used'], dict):
                team_data['metric_used'] = json.dumps(team_data['metric_used'])
            if 'type_coverage' in team_data and isinstance(team_data['type_coverage'], dict):
                team_data['type_coverage'] = json.dumps(team_data['type_coverage'])
            if 'stat_balance' in team_data and isinstance(team_data['stat_balance'], dict):
                team_data['stat_balance'] = json.dumps(team_data['stat_balance'])
            
            team_data['timestamp'] = datetime.now().isoformat()
            
            self.client.table('team_engine_output').insert(team_data).execute()
            logger.info(f"Saved Team Engine output for region: {team_data.get('region')}")
            return True
        except Exception as e:
            logger.error(f"Failed to save Team Engine output: {e}")
            return False
    
    def get_team_engine_outputs(self, region: Optional[str] = None) -> List[Dict]:
        """Get Team Engine outputs"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return []
        
        try:
            query = self.client.table('team_engine_output').select('*')
            if region:
                query = query.eq('region', region)
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get Team Engine outputs: {e}")
            return []
    
    # ==================== Challenger Selection Output ====================
    
    def save_challenger_selection_output(self, challenger_data: Dict[str, Any]) -> bool:
        """Save Challenger Selection output to database"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            # Ensure JSONB fields are properly formatted
            if 'gym_leader_team' in challenger_data and isinstance(challenger_data['gym_leader_team'], list):
                challenger_data['gym_leader_team'] = json.dumps(challenger_data['gym_leader_team'])
            if 'recommended_challenger_team' in challenger_data and isinstance(challenger_data['recommended_challenger_team'], list):
                challenger_data['recommended_challenger_team'] = json.dumps(challenger_data['recommended_challenger_team'])
            if 'counter_score' in challenger_data and isinstance(challenger_data['counter_score'], dict):
                challenger_data['counter_score'] = json.dumps(challenger_data['counter_score'])
            if 'matchup_analysis' in challenger_data and isinstance(challenger_data['matchup_analysis'], dict):
                challenger_data['matchup_analysis'] = json.dumps(challenger_data['matchup_analysis'])
            
            challenger_data['timestamp'] = datetime.now().isoformat()
            
            self.client.table('challenger_selection_output').insert(challenger_data).execute()
            logger.info(f"Saved Challenger Selection output for region: {challenger_data.get('challenger_region')}")
            return True
        except Exception as e:
            logger.error(f"Failed to save Challenger Selection output: {e}")
            return False
    
    def get_challenger_selection_outputs(self, region: Optional[str] = None) -> List[Dict]:
        """Get Challenger Selection outputs"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return []
        
        try:
            query = self.client.table('challenger_selection_output').select('*')
            if region:
                query = query.eq('challenger_region', region)
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get Challenger Selection outputs: {e}")
            return []
    
    # ==================== Predictions ====================
    
    def save_prediction(self, prediction_data: Dict[str, Any]) -> bool:
        """Save battle prediction to database"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            # Ensure JSONB fields are properly formatted
            if 'gym_leader_team' in prediction_data and isinstance(prediction_data['gym_leader_team'], list):
                prediction_data['gym_leader_team'] = json.dumps(prediction_data['gym_leader_team'])
            if 'challenger_team' in prediction_data and isinstance(prediction_data['challenger_team'], list):
                prediction_data['challenger_team'] = json.dumps(prediction_data['challenger_team'])
            if 'engines_used' in prediction_data and isinstance(prediction_data['engines_used'], list):
                prediction_data['engines_used'] = json.dumps(prediction_data['engines_used'])
            if 'matchup_matrix' in prediction_data and isinstance(prediction_data['matchup_matrix'], dict):
                prediction_data['matchup_matrix'] = json.dumps(prediction_data['matchup_matrix'])
            if 'factor_analysis' in prediction_data and isinstance(prediction_data['factor_analysis'], dict):
                prediction_data['factor_analysis'] = json.dumps(prediction_data['factor_analysis'])
            
            prediction_data['timestamp_before_battle'] = datetime.now().isoformat()
            
            self.client.table('predictions').insert(prediction_data).execute()
            logger.info(f"Saved prediction for match: {prediction_data.get('match_id')}")
            return True
        except Exception as e:
            logger.error(f"Failed to save prediction: {e}")
            return False
    
    def get_prediction(self, match_id: str) -> Optional[Dict]:
        """Get prediction by match ID"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return None
        
        try:
            response = self.client.table('predictions').select('*').eq('match_id', match_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get prediction: {e}")
            return None
    
    def get_all_predictions(self) -> List[Dict]:
        """Get all predictions"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return []
        
        try:
            response = self.client.table('predictions').select('*').execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get all predictions: {e}")
            return []
    
    # ==================== Ground Truth ====================
    
    def save_ground_truth(self, ground_truth_data: Dict[str, Any]) -> bool:
        """Save actual battle result to database"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            ground_truth_data['timestamp_after_battle'] = datetime.now().isoformat()
            
            self.client.table('ground_truth').insert(ground_truth_data).execute()
            logger.info(f"Saved ground truth for match: {ground_truth_data.get('match_id')}")
            return True
        except Exception as e:
            logger.error(f"Failed to save ground truth: {e}")
            return False
    
    def get_ground_truth(self, match_id: str) -> Optional[Dict]:
        """Get ground truth by match ID"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return None
        
        try:
            response = self.client.table('ground_truth').select('*').eq('match_id', match_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get ground truth: {e}")
            return None
    
    def get_all_ground_truth(self) -> List[Dict]:
        """Get all ground truth records"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return []
        
        try:
            response = self.client.table('ground_truth').select('*').execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get all ground truth: {e}")
            return []
    
    # ==================== Confusion Matrix ====================
    
    def save_confusion_matrix(self, matrix_data: Dict[str, Any]) -> bool:
        """Save confusion matrix to database"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            matrix_data['timestamp'] = datetime.now().isoformat()
            
            self.client.table('confusion_matrix').insert(matrix_data).execute()
            logger.info("Saved confusion matrix")
            return True
        except Exception as e:
            logger.error(f"Failed to save confusion matrix: {e}")
            return False
    
    def get_latest_confusion_matrix(self) -> Optional[Dict]:
        """Get latest confusion matrix"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return None
        
        try:
            response = self.client.table('confusion_matrix').select('*').order('timestamp', desc=True).limit(1).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Failed to get confusion matrix: {e}")
            return None
    
    # ==================== Audit Logs ====================
    
    def save_audit_log(self, audit_data: Dict[str, Any]) -> bool:
        """Save audit log entry"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            # Ensure JSONB fields are properly formatted
            if 'old_value' in audit_data and isinstance(audit_data['old_value'], dict):
                audit_data['old_value'] = json.dumps(audit_data['old_value'])
            if 'new_value' in audit_data and isinstance(audit_data['new_value'], dict):
                audit_data['new_value'] = json.dumps(audit_data['new_value'])
            
            audit_data['timestamp'] = datetime.now().isoformat()
            
            self.client.table('audit_logs').insert(audit_data).execute()
            logger.info(f"Saved audit log: {audit_data.get('action_done')}")
            return True
        except Exception as e:
            logger.error(f"Failed to save audit log: {e}")
            return False
    
    def get_audit_logs(self, user: Optional[str] = None) -> List[Dict]:
        """Get audit logs"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return []
        
        try:
            query = self.client.table('audit_logs').select('*')
            if user:
                query = query.eq('user_or_operator', user)
            response = query.order('timestamp', desc=True).execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get audit logs: {e}")
            return []
    
    # ==================== Battle Logs ====================
    
    def save_battle_log(self, battle_log_data: Dict[str, Any]) -> bool:
        """Save battle log entry"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return False
        
        try:
            # Ensure JSONB fields are properly formatted
            if 'gym_leader_team' in battle_log_data and isinstance(battle_log_data['gym_leader_team'], list):
                battle_log_data['gym_leader_team'] = json.dumps(battle_log_data['gym_leader_team'])
            if 'challenger_team' in battle_log_data and isinstance(battle_log_data['challenger_team'], list):
                battle_log_data['challenger_team'] = json.dumps(battle_log_data['challenger_team'])
            
            battle_log_data['timestamp'] = datetime.now().isoformat()
            
            self.client.table('battle_logs').insert(battle_log_data).execute()
            logger.info(f"Saved battle log for match: {battle_log_data.get('match_id')}")
            return True
        except Exception as e:
            logger.error(f"Failed to save battle log: {e}")
            return False
    
    def get_battle_logs(self, match_id: Optional[str] = None) -> List[Dict]:
        """Get battle logs"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return []
        
        try:
            query = self.client.table('battle_logs').select('*')
            if match_id:
                query = query.eq('match_id', match_id)
            response = query.order('timestamp', desc=True).execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Failed to get battle logs: {e}")
            return []
    
    # ==================== Analytics ====================
    
    def get_prediction_accuracy(self) -> Optional[float]:
        """Calculate prediction accuracy"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return None
        
        try:
            predictions = self.get_all_predictions()
            ground_truths = self.get_all_ground_truth()
            
            if not predictions or not ground_truths:
                return None
            
            correct = sum(1 for gt in ground_truths if gt.get('correct_prediction'))
            total = len(ground_truths)
            
            accuracy = correct / total if total > 0 else 0
            return accuracy
        except Exception as e:
            logger.error(f"Failed to calculate accuracy: {e}")
            return None
    
    def get_prediction_stats(self) -> Dict[str, Any]:
        """Get prediction statistics"""
        if not self.is_connected():
            logger.warning("Not connected to Supabase")
            return {}
        
        try:
            predictions = self.get_all_predictions()
            ground_truths = self.get_all_ground_truth()
            
            total_predictions = len(predictions)
            total_results = len(ground_truths)
            correct = sum(1 for gt in ground_truths if gt.get('correct_prediction'))
            incorrect = total_results - correct
            
            accuracy = correct / total_results if total_results > 0 else 0
            
            return {
                'total_predictions': total_predictions,
                'total_results': total_results,
                'correct': correct,
                'incorrect': incorrect,
                'accuracy': accuracy,
                'pending': total_predictions - total_results
            }
        except Exception as e:
            logger.error(f"Failed to get prediction stats: {e}")
            return {}


# Global instance
supabase_client = SupabaseClient()
