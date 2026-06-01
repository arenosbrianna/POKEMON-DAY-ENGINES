"""
Pokemon Engines CLI - Command-line interface for all three engines.
Provides easy access to Team Generation, Challenger Selection, and Battle Prediction.
"""

import argparse
import json
import sys
import logging
from typing import Optional
from datetime import datetime

from team_engine import TeamEngine, GYM_LEADER_SPECIALIZATIONS
from challenger_engine import ChallengerSelectionEngine
from prediction_engine import BattlePredictionEngine
from analytics import BattleLogger, BattleAnalytics, BattleRecorder
from pokeapi_handler import PokeAPIHandler
from config import CHALLENGER_ALLOWED_REGIONS

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PokemonEnginesCLI:
    """Command-line interface for Pokemon Engines."""
    
    def __init__(self):
        self.team_engine = TeamEngine()
        self.challenger_engine = ChallengerSelectionEngine()
        self.prediction_engine = BattlePredictionEngine()
        self.battle_logger = BattleLogger()
        self.analytics = BattleAnalytics(self.battle_logger)
        self.recorder = BattleRecorder(self.battle_logger)
        self.battle_counter = 0
    
    def print_header(self, text: str):
        """Print formatted header."""
        print(f"\n{'='*60}")
        print(f"  {text}")
        print(f"{'='*60}\n")
    
    def print_pokemon_list(self, pokemon_list, title: str = "Team"):
        """Pretty print a list of Pokemon."""
        print(f"\n{title}:")
        print("-" * 60)
        for i, pokemon in enumerate(pokemon_list, 1):
            name = pokemon.get('name', 'Unknown')
            types = ', '.join(pokemon.get('types', []))
            stats = pokemon.get('stats', {})
            print(f"{i}. {name:<20} | Types: {types:<25}")
            print(f"   HP: {stats.get('hp', 0):<3} | ATK: {stats.get('attack', 0):<3} | DEF: {stats.get('defense', 0):<3} | SP.ATK: {stats.get('sp_atk', 0):<3} | SP.DEF: {stats.get('sp_def', 0):<3} | SPD: {stats.get('speed', 0):<3}")
    
    def generate_gym_team(self, args):
        """Generate a Gym Leader team."""
        self.print_header("TEAM ENGINE - Generate Gym Leader Team")
        
        region = args.region.lower()
        gym_type = args.type.lower()
        difficulty = args.difficulty.lower()
        
        # STRICT REGION VALIDATION for Team Engine
        if region not in CHALLENGER_ALLOWED_REGIONS:
            print(f"❌ Invalid region for Team Engine: '{region}'")
            print(f"   Team Engine ONLY supports: {', '.join(sorted(CHALLENGER_ALLOWED_REGIONS)).upper()}")
            print(f"   - Hoenn (Gen 3: Pokemon 1-386)")
            print(f"   - Sinnoh (Gen 4: Pokemon 1-493)")
            print(f"   - Galar (Gen 8: Pokemon 1-898)")
            return
        
        if gym_type not in GYM_LEADER_SPECIALIZATIONS:
            print(f"❌ Unknown type: {gym_type}")
            print(f"Available types: {', '.join(GYM_LEADER_SPECIALIZATIONS.keys())}")
            return
        
        # Get specialization
        spec = GYM_LEADER_SPECIALIZATIONS[gym_type]
        
        print(f"Generating {difficulty} {gym_type}-type Gym Leader team for {region.upper()}...")
        
        # Generate team
        report = self.team_engine.generate_team(
            region=region,
            primary_type=spec['primary'],
            secondary_types=spec['secondary'],
            difficulty=difficulty
        )
        
        if report.get('error'):
            print(f"❌ Error: {report['error']}")
            return
        
        # Display results
        self.print_pokemon_list(report['team'], "Generated Gym Leader Team")
        
        print(f"\n📊 Team Statistics:")
        print(f"  Power Score: {report['stats']['power_score']}/100")
        print(f"  Type Coverage: {', '.join(report['stats']['type_coverage'].keys())}")
        
        balance = report['stats']['stat_balance']
        print(f"  Composition: {balance['physical_attackers']} Physical | {balance['special_attackers']} Special | {balance['defenders']} Defenders")
        
        if not report['is_valid']:
            print(f"\n⚠️  Violations: {', '.join(report['violations'])}")
        else:
            print(f"\n✅ Team is valid and ready for battle!")
        
        # Save to file
        self._save_team_to_file(report, f"gym_team_{gym_type}_{region}.json")
    
    def select_challengers(self, args):
        """Select challenger team that counters a Gym Leader team."""
        self.print_header("CHALLENGER SELECTION ENGINE - Counter-Pick Team")
        
        if not args.gym_file:
            print("❌ Please provide a Gym Leader team file with --gym-file")
            return
        
        try:
            with open(args.gym_file, 'r') as f:
                gym_data = json.load(f)
                gym_team = gym_data.get('team', [])
        except FileNotFoundError:
            print(f"❌ Team file not found: {args.gym_file}")
            return
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON in team file: {args.gym_file}")
            return
        
        if not gym_team:
            print("❌ No team data found in gym file")
            return
        
        region = args.region.lower()
        strategy = args.strategy.lower()
        
        # STRICT REGION VALIDATION for Challenger Selection Engine
        if region not in CHALLENGER_ALLOWED_REGIONS:
            print(f"❌ Invalid region for Challenger Selection: '{region}'")
            print(f"   Challenger Selection Engine ONLY supports: {', '.join(sorted(CHALLENGER_ALLOWED_REGIONS)).upper()}")
            print(f"   - Hoenn (Gen 3: Pokemon 1-386)")
            print(f"   - Sinnoh (Gen 4: Pokemon 1-493)")
            print(f"   - Galar (Gen 8: Pokemon 1-898)")
            return
        
        print(f"Selecting {strategy} counter-team from {region.upper()}...")
        print("Against Gym Leader team:")
        self.print_pokemon_list(gym_team, "Gym Leader Team")
        
        # Select challengers
        report = self.challenger_engine.select_counters_for_team(
            gym_team,
            region=region,
            strategy=strategy
        )
        
        if report.get('error'):
            print(f"❌ Error: {report['error']}")
            return
        
        # Display results
        self.print_pokemon_list(report['team'], "Selected Challenger Team")
        
        print(f"\n📊 Team Statistics:")
        print(f"  Power Score: {report['stats']['power_score']}/100")
        print(f"  Strategy: {strategy.upper()}")
        
        if not report['is_valid']:
            print(f"\n⚠️  Violations: {', '.join(report['violations'])}")
        else:
            print(f"\n✅ Team is valid and ready for battle!")
        
        # Save to file
        self._save_team_to_file(report, f"challenger_team_{region}_{strategy}.json")
    
    def predict_battle(self, args):
        """Predict outcome of a battle between two teams."""
        self.print_header("BATTLE PREDICTION ENGINE - Battle Outcome Prediction")
        
        # Load teams
        try:
            with open(args.gym_file, 'r') as f:
                gym_data = json.load(f)
                gym_team = gym_data.get('team', [])
            
            with open(args.challenger_file, 'r') as f:
                challenger_data = json.load(f)
                challenger_team = challenger_data.get('team', [])
        except FileNotFoundError as e:
            print(f"❌ File not found: {e}")
            return
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON: {e}")
            return
        
        if not gym_team or not challenger_team:
            print("❌ One or both teams are empty")
            return
        
        gym_name = args.gym_name or "Gym Leader"
        challenger_name = args.challenger_name or "Challenger"
        
        print(f"Predicting battle between '{gym_name}' and '{challenger_name}'...")
        
        # Predict
        prediction = self.prediction_engine.predict_battle(
            gym_team,
            challenger_team,
            team_a_name=gym_name,
            team_b_name=challenger_name
        )
        
        # Display results
        print(f"\n🔮 Battle Prediction:")
        print(f"  Predicted Winner: {prediction['predicted_winner']}")
        print(f"  Confidence: {prediction['confidence']*100:.1f}%")
        print(f"  {gym_name} Win Rate: {prediction['team_a_win_probability']*100:.1f}%")
        print(f"  {challenger_name} Win Rate: {prediction['team_b_win_probability']*100:.1f}%")
        
        print(f"\n📈 Analysis:")
        print(f"  Type Advantage Factor: {prediction['factors']['type_advantage_factor']}")
        print(f"  Stats Advantage Factor: {prediction['factors']['stats_factor']}")
        print(f"  Speed Advantage Factor: {prediction['factors']['speed_factor']}")
        
        # Record prediction
        self.battle_logger.record_prediction(prediction)
        self.battle_counter += 1
        
        print(f"\n✅ Prediction recorded (Battle #{self.battle_counter})")
        
        # Save prediction to file
        self._save_prediction_to_file(prediction, f"prediction_{self.battle_counter}.json")
    
    def record_result(self, args):
        """Record actual battle result."""
        self.print_header("RECORD BATTLE RESULT")
        
        if not args.battle_id:
            print("❌ Please provide a battle ID with --battle-id")
            return
        
        if not args.winner:
            print("❌ Please provide the winner with --winner")
            return
        
        battle_id = int(args.battle_id)
        winner = args.winner
        replay_link = args.replay or "N/A"
        
        # Record result
        self.battle_logger.record_battle_result(
            battle_id,
            winner,
            args.gym_name or "Gym Leader",
            args.challenger_name or "Challenger",
            {'replay_link': replay_link}
        )
        
        print(f"✅ Battle result recorded!")
        print(f"  Battle ID: {battle_id}")
        print(f"  Winner: {winner}")
        print(f"  Replay: {replay_link}")
    
    def show_analytics(self, args):
        """Display analytics and metrics."""
        self.print_header("ANALYTICS & METRICS")
        
        report = self.analytics.generate_report()
        
        print("📊 Summary Statistics:")
        summary = report['summary']
        print(f"  Total Predictions: {summary['total_predictions']}")
        print(f"  Battles Completed: {summary['total_battles_completed']}")
        print(f"  Pending Battles: {summary['pending_battles']}")
        print(f"  Average Confidence: {summary['average_confidence']*100:.1f}%")
        
        print("\n🎯 Model Metrics:")
        metrics = report['metrics']
        print(f"  Accuracy: {metrics['accuracy']*100:.1f}%")
        print(f"  Precision: {metrics['precision']*100:.1f}%")
        print(f"  Recall: {metrics['recall']*100:.1f}%")
        print(f"  F1-Score: {metrics['f1_score']:.3f}")
        
        print("\nConfusion Matrix:")
        cm = report['confusion_matrix']
        print(f"  True Positives: {cm['true_positives']}")
        print(f"  True Negatives: {cm['true_negatives']}")
        print(f"  False Positives: {cm['false_positives']}")
        print(f"  False Negatives: {cm['false_negatives']}")
        
        # Save report
        self.analytics.save_report()
    
    def _save_team_to_file(self, team_data: dict, filename: str):
        """Save team data to JSON file."""
        file_path = f"outputs/{filename}"
        try:
            import os
            os.makedirs("outputs", exist_ok=True)
            with open(file_path, 'w') as f:
                json.dump(team_data, f, indent=2)
            print(f"\n💾 Team saved to: {file_path}")
        except Exception as e:
            logger.error(f"Error saving team: {e}")
    
    def _save_prediction_to_file(self, prediction: dict, filename: str):
        """Save prediction to JSON file."""
        file_path = f"outputs/{filename}"
        try:
            import os
            os.makedirs("outputs", exist_ok=True)
            with open(file_path, 'w') as f:
                json.dump(prediction, f, indent=2)
            print(f"💾 Prediction saved to: {file_path}")
        except Exception as e:
            logger.error(f"Error saving prediction: {e}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Pokemon Day Engines - Team Generation, Selection & Battle Prediction",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a Fire-type Gym Leader team for Kanto
  python main.py team-gen --region kanto --type fire --difficulty normal
  
  # Select a counter team
  python main.py counter-pick --region johto --gym-file gym_team_fire_kanto.json --strategy balanced
  
  # Predict battle outcome
  python main.py predict --gym-file gym_team.json --challenger-file challenger_team.json
  
  # View analytics
  python main.py analytics
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Team Generation
    team_parser = subparsers.add_parser('team-gen', help='Generate Gym Leader team')
    team_parser.add_argument('--region', required=True, choices=['hoenn', 'sinnoh', 'galar'], help='Pokemon region (Hoenn, Sinnoh, or Galar only)')
    team_parser.add_argument('--type', required=True, help='Gym Leader type specialization')
    team_parser.add_argument('--difficulty', default='normal', choices=['easy', 'normal', 'hard'], help='Team difficulty')
    
    # Challenger Selection - STRICT REGION REQUIREMENT
    counter_parser = subparsers.add_parser('counter-pick', help='Select challenger team')
    counter_parser.add_argument('--region', required=True, choices=['hoenn', 'sinnoh', 'galar'], help='Challenger region (Hoenn, Sinnoh, or Galar only)')
    counter_parser.add_argument('--gym-file', required=True, help='Path to Gym Leader team JSON')
    counter_parser.add_argument('--strategy', default='balanced', choices=['aggressive', 'balanced', 'defensive'], help='Selection strategy')
    
    # Battle Prediction
    predict_parser = subparsers.add_parser('predict', help='Predict battle outcome')
    predict_parser.add_argument('--gym-file', required=True, help='Path to Gym Leader team JSON')
    predict_parser.add_argument('--challenger-file', required=True, help='Path to Challenger team JSON')
    predict_parser.add_argument('--gym-name', default='Gym Leader', help='Gym Leader name')
    predict_parser.add_argument('--challenger-name', default='Challenger', help='Challenger name')
    
    # Record Result
    result_parser = subparsers.add_parser('record-result', help='Record battle result')
    result_parser.add_argument('--battle-id', required=True, help='Battle ID')
    result_parser.add_argument('--winner', required=True, help='Battle winner')
    result_parser.add_argument('--gym-name', default='Gym Leader', help='Gym Leader name')
    result_parser.add_argument('--challenger-name', default='Challenger', help='Challenger name')
    result_parser.add_argument('--replay', help='Pokemon Showdown replay link')
    
    # Analytics
    analytics_parser = subparsers.add_parser('analytics', help='Show analytics and metrics')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = PokemonEnginesCLI()
    
    if args.command == 'team-gen':
        cli.generate_gym_team(args)
    elif args.command == 'counter-pick':
        cli.select_challengers(args)
    elif args.command == 'predict':
        cli.predict_battle(args)
    elif args.command == 'record-result':
        cli.record_result(args)
    elif args.command == 'analytics':
        cli.show_analytics(args)


if __name__ == '__main__':
    main()
