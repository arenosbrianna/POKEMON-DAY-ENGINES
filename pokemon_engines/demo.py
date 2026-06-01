"""
QUICK START GUIDE - Pokemon Engines Demonstration
Run this script to see all three engines in action.
"""

import sys
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def print_banner(text):
    """Print formatted banner."""
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")

def demo_team_engine():
    """Demonstrate Team Engine."""
    print_banner("DEMO 1: TEAM ENGINE - Generate Gym Leader Team")
    
    from team_engine import TeamEngine
    
    engine = TeamEngine()
    logger.info("Generating Fire-type Gym Leader team for Hoenn...")
    
    report = engine.generate_team(
        region='hoenn',
        primary_type='fire',
        difficulty='normal'
    )
    
    if report.get('error'):
        logger.error(f"Error: {report['error']}")
        return
    
    print(f"\n✅ TEAM GENERATED - Power Score: {report['stats']['power_score']}/100\n")
    
    for i, pokemon in enumerate(report['team'], 1):
        stats = pokemon['stats']
        print(f"{i}. {pokemon['name']:<20} Types: {', '.join(pokemon['types']):<20}")
        print(f"   HP:{stats['hp']:<3} ATK:{stats['attack']:<3} DEF:{stats['defense']:<3} SP.ATK:{stats['sp_atk']:<3} SP.DEF:{stats['sp_def']:<3} SPD:{stats['speed']:<3}")
    
    return report


def demo_challenger_engine(gym_team):
    """Demonstrate Challenger Selection Engine."""
    print_banner("DEMO 2: CHALLENGER ENGINE - Counter-Pick Selection")
    
    from challenger_engine import ChallengerSelectionEngine
    
    engine = ChallengerSelectionEngine()
    logger.info("Selecting balanced counter-team from Sinnoh...")
    
    report = engine.select_counters_for_team(
        opponent_team=gym_team,
        region='sinnoh',
        strategy='balanced'
    )
    
    if report.get('error'):
        logger.error(f"Error: {report['error']}")
        return
    
    print(f"\n✅ COUNTER-TEAM SELECTED - Power Score: {report['stats']['power_score']}/100\n")
    
    for i, pokemon in enumerate(report['team'], 1):
        stats = pokemon['stats']
        print(f"{i}. {pokemon['name']:<20} Types: {', '.join(pokemon['types']):<20}")
        print(f"   HP:{stats['hp']:<3} ATK:{stats['attack']:<3} DEF:{stats['defense']:<3} SP.ATK:{stats['sp_atk']:<3} SP.DEF:{stats['sp_def']:<3} SPD:{stats['speed']:<3}")
    
    return report


def demo_prediction_engine(gym_team, challenger_team):
    """Demonstrate Battle Prediction Engine."""
    print_banner("DEMO 3: PREDICTION ENGINE - Battle Outcome Prediction")
    
    from prediction_engine import BattlePredictionEngine
    
    engine = BattlePredictionEngine()
    logger.info("Predicting battle outcome...")
    
    prediction = engine.predict_battle(
        team_a=gym_team,
        team_b=challenger_team,
        team_a_name="Gym Leader Wallace (Hoenn)",
        team_b_name="Challenger Cynthia (Sinnoh)"
    )
    
    print(f"\n🔮 BATTLE PREDICTION RESULTS:\n")
    print(f"  Predicted Winner:     {prediction['predicted_winner']}")
    print(f"  Confidence Level:     {prediction['confidence']*100:.1f}%")
    print(f"  Team A Win Rate:      {prediction['team_a_win_probability']*100:.1f}%")
    print(f"  Team B Win Rate:      {prediction['team_b_win_probability']*100:.1f}%")
    
    print(f"\n📊 CONTRIBUTING FACTORS:\n")
    factors = prediction['factors']
    print(f"  Type Advantage:       {factors['type_advantage_factor']:+.2f} (40% weight)")
    print(f"  Stats Comparison:     {factors['stats_factor']:+.2f} (35% weight)")
    print(f"  Speed Advantage:      {factors['speed_factor']:+.2f} (15% weight)")
    
    team_a_strength = prediction['strength_analysis']['team_a']
    team_b_strength = prediction['strength_analysis']['team_b']
    
    print(f"\n💪 TEAM STRENGTHS:\n")
    print(f"  Gym Leader (Team A):")
    print(f"    Average Stats:     {team_a_strength['average_stats']:.1f}")
    print(f"    Average Speed:     {team_a_strength['average_speed']:.1f}")
    print(f"    Power Score:       {team_a_strength['power_score']:.1f}/100")
    
    print(f"\n  Challenger (Team B):")
    print(f"    Average Stats:     {team_b_strength['average_stats']:.1f}")
    print(f"    Average Speed:     {team_b_strength['average_speed']:.1f}")
    print(f"    Power Score:       {team_b_strength['power_score']:.1f}/100")
    
    return prediction


def demo_analytics():
    """Demonstrate Analytics System."""
    print_banner("DEMO 4: ANALYTICS - Metrics & Performance")
    
    from analytics import BattleLogger, BattleAnalytics
    
    logger_sys = BattleLogger()
    analytics = BattleAnalytics(logger_sys)
    
    # Generate sample data (simulated)
    print("📊 ANALYTICS DASHBOARD:\n")
    
    report = analytics.generate_report()
    
    summary = report['summary']
    metrics = report['metrics']
    cm = report['confusion_matrix']
    
    print(f"  Total Predictions:    {summary['total_predictions']}")
    print(f"  Battles Completed:    {summary['total_battles_completed']}")
    print(f"  Average Confidence:   {summary['average_confidence']*100:.1f}%")
    
    print(f"\n🎯 MODEL PERFORMANCE METRICS:\n")
    print(f"  Accuracy:             {metrics['accuracy']*100:.1f}%")
    print(f"  Precision:            {metrics['precision']*100:.1f}%")
    print(f"  Recall:               {metrics['recall']*100:.1f}%")
    print(f"  F1-Score:             {metrics['f1_score']:.3f}")
    
    print(f"\n📈 CONFUSION MATRIX:\n")
    print(f"  True Positives:       {cm['true_positives']}")
    print(f"  True Negatives:       {cm['true_negatives']}")
    print(f"  False Positives:      {cm['false_positives']}")
    print(f"  False Negatives:      {cm['false_negatives']}")
    print(f"  Total:                {cm['total_predictions']}")


def run_demo():
    """Run complete demonstration."""
    print_banner("POKEMON DAY ENGINES - COMPLETE DEMONSTRATION")
    
    print("This demo will show all three engines in action:\n")
    print("  1. Team Engine - Generate optimized Gym Leader teams")
    print("  2. Challenger Engine - Select strategic counter-teams")
    print("  3. Prediction Engine - Predict battle outcomes")
    print("  4. Analytics - View metrics and performance")
    print("\nLet's begin!\n")
    
    input("Press ENTER to continue...")
    
    try:
        # Run demos
        gym_team = demo_team_engine()
        if not gym_team:
            return
        
        input("\n\nPress ENTER to continue to Challenge Selection...")
        challenger_team = demo_challenger_engine(gym_team['team'])
        if not challenger_team:
            return
        
        input("\n\nPress ENTER to continue to Battle Prediction...")
        prediction = demo_prediction_engine(gym_team['team'], challenger_team['team'])
        
        input("\n\nPress ENTER to continue to Analytics...")
        demo_analytics()
        
        # Summary
        print_banner("DEMONSTRATION COMPLETE")
        
        print("✅ All engines are working perfectly!\n")
        print("NEXT STEPS:\n")
        print("1. Use command-line interface:")
        print("   python main.py team-gen --region hoenn --type fire\n")
        print("2. Or integrate directly in Python:")
        print("   from team_engine import TeamEngine")
        print("   engine = TeamEngine()")
        print("   team = engine.generate_team('hoenn', 'fire')\n")
        print("3. Read README.md for complete documentation\n")
        
    except KeyboardInterrupt:
        print("\n\n❌ Demo interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error during demo: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    run_demo()
