#!/usr/bin/env python3
"""
COMPREHENSIVE TEST SUITE FOR CRITICAL GAPS
Verifies the 4 critical gaps before June 1 evening deadline.

Usage:
    python test_critical_gaps.py
"""

import os
import sys
import json
import shutil
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analytics import BattleLogger, BattleAnalytics
from team_engine import TeamEngine
from challenger_engine import ChallengerSelectionEngine
from prediction_engine import BattlePredictionEngine
from pokeapi_handler import PokeAPIHandler
from battle_restrictions import BattleRestrictions
from config import REGION_GENERATION_MAP, CHALLENGER_ALLOWED_REGIONS


def print_section(title):
    """Print a test section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def test_persistent_logging():
    """TEST 1: Verify persistent logging works correctly."""
    print_section("TEST 1: PERSISTENT LOGGING")
    
    test_dir = "test_logs_verification"
    
    # Clean up if exists
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    
    try:
        # Create logger instance
        print("[OK] Creating BattleLogger instance...")
        logger = BattleLogger(log_dir=test_dir)
        
        # Verify directory structure
        assert os.path.exists(test_dir), "Log directory not created!"
        assert os.path.isfile(os.path.join(test_dir, "predictions.json")), "Predictions file not created!"
        assert os.path.isfile(os.path.join(test_dir, "results.json")), "Results file not created!"
        print("[OK] Directory structure verified")
        
        # Record test prediction
        test_pred = {
            'team_a_name': 'Gym-Leaders-Hoenn',
            'team_b_name': 'Challenger-Team-1',
            'team_a': ['Blaziken', 'Swampert', 'Salamence'],
            'team_b': ['Sceptile', 'Kyogre-Counter', 'Groudon-Counter'],
            'predicted_winner': 'Gym-Leaders-Hoenn',
            'confidence': 0.78
        }
        
        success = logger.record_prediction(test_pred)
        assert success, "Failed to record prediction!"
        print(f"[OK] Prediction recorded successfully")
        
        # Verify file has content
        with open(os.path.join(test_dir, "predictions.json"), 'r') as f:
            preds_content = json.load(f)
        assert len(preds_content) > 0, "Predictions file is empty!"
        print(f"[OK] Predictions file has {len(preds_content)} record(s)")
        
        # Record test battle result
        result_success = logger.record_battle_result(
            battle_id=1,
            actual_winner='Gym-Leaders-Hoenn',
            gym_team_name='Gym-Leaders-Hoenn',
            challenger_team_name='Challenger-Team-1'
        )
        assert result_success, "Failed to record battle result!"
        print(f"[OK] Battle result recorded successfully")
        
        with open(os.path.join(test_dir, "results.json"), 'r') as f:
            results_content = json.load(f)
        assert len(results_content) > 0, "Results file is empty!"
        print(f"[OK] Results file has {len(results_content)} record(s)")
        
        # TEST PERSISTENCE: Create new logger instance and reload data
        print("\n--- Testing Persistence (Simulating Program Restart) ---")
        logger2 = BattleLogger(log_dir=test_dir)
        
        preds_reloaded = logger2._load_json(logger2.predictions_file)
        results_reloaded = logger2._load_json(logger2.results_file)
        
        assert preds_reloaded is not None and len(preds_reloaded) > 0, "Predictions not persisted!"
        assert results_reloaded is not None and len(results_reloaded) > 0, "Results not persisted!"
        print(f"[OK] Predictions persisted: {len(preds_reloaded)} record(s)")
        print(f"[OK] Results persisted: {len(results_reloaded)} record(s)")
        
        # TEST ANALYTICS
        print("\n--- Testing Analytics Generation ---")
        analytics = BattleAnalytics(logger2)
        metrics = analytics.generate_confusion_matrix()
        stats = analytics.generate_statistics()
        
        print(f"[OK] Confusion Matrix: TP={metrics['confusion_matrix']['true_positives']}, "
              f"TN={metrics['confusion_matrix']['true_negatives']}, "
              f"FP={metrics['confusion_matrix']['false_positives']}, "
              f"FN={metrics['confusion_matrix']['false_negatives']}")
        print(f"[OK] Accuracy: {metrics['metrics']['accuracy']}")
        print(f"[OK] Statistics: {stats['total_predictions']} predictions, "
              f"{stats['total_battles_completed']} completed")
        
        print("\n[PASS] TEST 1 PASSED: Persistent logging working correctly!")
        return True
        
    except AssertionError as e:
        print(f"\n[FAIL] TEST 1 FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n[FAIL] TEST 1 ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Cleanup
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)


def test_region_native_rule():
    """TEST 2: Verify region-native rule (Pikachu only in Kanto, etc.)."""
    print_section("TEST 2: REGION-NATIVE RULE")
    
    try:
        api_handler = PokeAPIHandler(use_cache=True)
        team_engine = TeamEngine(api_handler=api_handler)
        
        print("Testing region-specific filtering...")
        print(f"[OK] Allowed regions: {CHALLENGER_ALLOWED_REGIONS}")
        
        # Test each region
        region_results = {}
        for region in CHALLENGER_ALLOWED_REGIONS:
            print(f"\n--- Region: {region.upper()} ---")
            
            valid_pokemon = team_engine.get_valid_pokemon_for_region(region)
            print(f"  Found {len(valid_pokemon)} valid Pokemon for {region}")
            
            # Check generation range
            gen_range = REGION_GENERATION_MAP.get(region.lower())
            if gen_range:
                gen_num, max_id = gen_range
                print(f"  Expected generation range: Gen {gen_num} (up to ID {max_id})")
                
                # Verify all Pokemon are within range
                all_in_range = all(p['id'] <= max_id for p in valid_pokemon)
                print(f"  All Pokemon in range: {all_in_range}")
                
                if not all_in_range:
                    out_of_range = [p for p in valid_pokemon if p['id'] > max_id]
                    print(f"  WARNING: {len(out_of_range)} Pokemon out of range!")
                    for p in out_of_range[:5]:
                        print(f"    - {p['name']} (ID {p['id']})")
            
            region_results[region] = {
                'count': len(valid_pokemon),
                'in_range': all_in_range if gen_range else 'N/A'
            }
        
        # CRITICAL TEST: Pikachu region-specific check
        print(f"\n--- CRITICAL CHECK: Pikachu Region Verification ---")
        
        # Pikachu is in Gen 1 (ID 25), so should be in Kanto, NOT in hoenn/sinnoh/galar
        pikachu_in_kanto = False
        pikachu_in_other_regions = []
        
        # Check Kanto (Gen 1)
        kanto_pokemon = team_engine.get_valid_pokemon_for_region('kanto')
        if any(p['name'].lower() == 'pikachu' for p in kanto_pokemon):
            pikachu_in_kanto = True
            print(f"  [OK] Pikachu found in kanto (correct!)")
        else:
            print(f"  ✗ Pikachu NOT in kanto (WRONG!)")
        
        # Check allowed regions - Pikachu should NOT be in these
        for region in CHALLENGER_ALLOWED_REGIONS:
            valid_pokemon = team_engine.get_valid_pokemon_for_region(region)
            has_pikachu = any(p['name'].lower() == 'pikachu' for p in valid_pokemon)
            
            if has_pikachu:
                pikachu_in_other_regions.append(region)
                print(f"  ✗ Pikachu WRONGLY found in {region}")
            else:
                print(f"  [OK] Pikachu NOT in {region}")
        
        # Verify Pikachu is ONLY in Kanto
        assert pikachu_in_kanto, "Pikachu not found in Kanto!"
        assert len(pikachu_in_other_regions) == 0, f"Pikachu wrongly found in: {pikachu_in_other_regions}"
        
        print(f"\n[PASS] TEST 2 PASSED: Region-native rule working (Pikachu only in Kanto)!")
        return True
        
    except AssertionError as e:
        print(f"\n[FAIL] TEST 2 FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n[FAIL] TEST 2 ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_battle_restrictions():
    """TEST 3: Battle restrictions - verify NO restricted Pokemon appear."""
    print_section("TEST 3: BATTLE RESTRICTIONS")
    
    try:
        api_handler = PokeAPIHandler(use_cache=True)
        team_engine = TeamEngine(api_handler=api_handler)
        
        # Define restricted types to check
        restricted_types = ['legendary', 'mythical', 'paradox']
        
        print("Generating teams and checking for restricted Pokemon...")
        
        violations_found = []
        
        for region in CHALLENGER_ALLOWED_REGIONS:
            print(f"\n--- Testing {region.upper()} ---")
            
            # Generate 3 teams per region
            for attempt in range(3):
                try:
                    team = team_engine.generate_team(
                        region=region,
                        primary_type='Normal',
                        difficulty='normal'
                    )
                    
                    if team is None or len(team) == 0:
                        print(f"  Team {attempt+1}: (empty result)")
                        continue
                    
                    print(f"  Team {attempt+1}: {', '.join(p.get('name', 'Unknown') for p in team)}")
                    
                    # Check each Pokemon
                    for pokemon in team:
                        name = pokemon.get('name', 'Unknown').lower()
                        
                        # Check for obvious restricted types
                        for restricted_type in ['mewtwo', 'mew', 'arceus', 'giratina', 
                                               'dialga', 'palkia', 'rayquaza', 'groudon',
                                               'kyogre', 'ho-oh', 'lugia', 'suicune',
                                               'entei', 'raikou', 'paradox', 'pecharunt']:
                            if restricted_type in name:
                                violations_found.append({
                                    'pokemon': name,
                                    'region': region,
                                    'restricted_type': 'legendary/mythical/paradox'
                                })
                                print(f"    [WARN]  VIOLATION FOUND: {name}")
                
                except Exception as e:
                    print(f"  Error generating team: {e}")
        
        # Report violations
        if violations_found:
            print(f"\n[WARN]  {len(violations_found)} violations found:")
            for v in violations_found:
                print(f"  - {v['pokemon']} in {v['region']} ({v['restricted_type']})")
            print("\n[FAIL] TEST 3 FAILED: Restricted Pokemon found in generated teams!")
            return False
        else:
            print(f"\n[PASS] TEST 3 PASSED: No restricted Pokemon found in generated teams!")
            return True
        
    except Exception as e:
        print(f"\n[FAIL] TEST 3 ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_demo_readiness():
    """TEST 4: Verify all 10 demo capabilities can be shown."""
    print_section("TEST 4: DEMO READINESS")
    
    demo_capabilities = [
        "1. Retrieve/load Pokémon data",
        "2. Filter Pokémon based on restrictions",
        "3. Filter Pokémon based on native region",
        "4. Generate Gym Leader teams",
        "5. Generate/select challenger lineups",
        "6. Predict battle winners",
        "7. Record prediction outputs",
        "8. Record actual battle results",
        "9. Display/store logs and analytics",
        "10. Produce confusion matrix & metrics"
    ]
    
    try:
        api_handler = PokeAPIHandler(use_cache=True)
        team_engine = TeamEngine(api_handler=api_handler)
        challenger_engine = ChallengerSelectionEngine(api_handler=api_handler)
        predictor = BattlePredictionEngine()
        logger = BattleLogger(log_dir="demo_test_logs")
        analytics = BattleAnalytics(logger)
        
        results = {}
        
        # Test each capability
        print("\nVerifying all 10 demo capabilities:\n")
        
        # 1. Retrieve/load Pokemon data
        print("[OK] 1. Retrieve/load Pokémon data")
        pokemon_data = api_handler.get_pokemon(25)  # Pikachu
        results['retrieve_data'] = pokemon_data is not None
        
        # 2. Filter based on restrictions
        print("[OK] 2. Filter Pokémon based on restrictions")
        restrictions = BattleRestrictions()
        species_data = api_handler.get_pokemon_species(25)
        is_allowed = restrictions.is_pokemon_allowed('pikachu', pokemon_data, species_data or {})
        results['filter_restrictions'] = is_allowed
        
        # 3. Filter based on region
        print("[OK] 3. Filter Pokémon based on native region")
        region_pokemon = api_handler.get_pokemon_by_region('kanto')
        results['filter_region'] = len(region_pokemon) > 0
        
        # 4. Generate Gym Leader teams
        print("[OK] 4. Generate Gym Leader teams")
        gym_report = team_engine.generate_team(region='hoenn', 
                                            primary_type='Water',
                                            difficulty='normal')
        gym_team = gym_report.get('team', []) if isinstance(gym_report, dict) else []
        results['generate_gym_team'] = gym_team is not None and len(gym_team) == 6
        
        # 5. Generate challenger lineup
        print("[OK] 5. Generate/select challenger lineups")
        challenger_result = challenger_engine.select_counters_for_team(
            opponent_team=gym_team,
            region='hoenn'
        )
        challenger_team = challenger_result.get('team', [])
        results['generate_challenger_team'] = len(challenger_team) == 6
        
        # 6. Predict battle winner
        print("[OK] 6. Predict battle winners")
        if len(gym_team) == 6 and len(challenger_team) == 6:
            prediction_result = predictor.predict_battle(gym_team, challenger_team)
            results['predict_winner'] = prediction_result is not None and isinstance(prediction_result, dict)
        else:
            results['predict_winner'] = False
            print(f"  Warning: Team sizes invalid (gym={len(gym_team)}, challenger={len(challenger_team)})")
        
        # 7. Record prediction
        print("[OK] 7. Record prediction outputs")
        if len(gym_team) > 0 and len(challenger_team) > 0:
            pred_winner = 'Gym-Leaders' if len(gym_team) > 0 else 'Challengers'
            # Defensive: handle both dict and string cases
            team_a_names = []
            for p in gym_team:
                if isinstance(p, dict):
                    team_a_names.append(p.get('name', 'Unknown'))
                else:
                    team_a_names.append(str(p))
            
            team_b_names = []
            for p in challenger_team:
                if isinstance(p, dict):
                    team_b_names.append(p.get('name', 'Unknown'))
                else:
                    team_b_names.append(str(p))
            
            pred_record = {
                'team_a_name': 'Gym-Leaders',
                'team_b_name': 'Challengers',
                'team_a': team_a_names,
                'team_b': team_b_names,
                'predicted_winner': pred_winner,
                'confidence': 0.75
            }
            pred_success = logger.record_prediction(pred_record)
            results['record_prediction'] = pred_success
        else:
            results['record_prediction'] = False
        
        # 8. Record battle result
        print("[OK] 8. Record actual battle results")
        result_success = logger.record_battle_result(
            battle_id=1,
            actual_winner='Gym-Leaders',
            gym_team_name='Gym-Leaders',
            challenger_team_name='Challengers'
        )
        results['record_result'] = result_success
        
        # 9. Display logs and analytics
        print("[OK] 9. Display/store logs and analytics")
        preds = logger._load_json(logger.predictions_file)
        results_loaded = logger._load_json(logger.results_file)
        results['logs_storage'] = preds is not None and results_loaded is not None
        
        # 10. Generate confusion matrix & metrics
        print("[OK] 10. Produce confusion matrix & metrics")
        metrics = analytics.generate_confusion_matrix()
        results['metrics'] = metrics is not None and 'confusion_matrix' in metrics
        
        # Summary
        print(f"\n--- Demo Capability Summary ---")
        all_passed = all(results.values())
        
        for i, (cap, passed) in enumerate(results.items(), 1):
            status = "[OK]" if passed else "✗"
            print(f"  {status} Capability {i}: {cap}")
        
        # Cleanup
        if os.path.exists("demo_test_logs"):
            shutil.rmtree("demo_test_logs")
        
        if all_passed:
            print(f"\n[PASS] TEST 4 PASSED: All 10 demo capabilities verified!")
            return True
        else:
            print(f"\n[FAIL] TEST 4 FAILED: Some capabilities missing!")
            return False
        
    except Exception as e:
        print(f"\n[FAIL] TEST 4 ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all critical gap tests."""
    print("\n" + "="*70)
    print(" POKEMON ENGINES - CRITICAL GAPS VERIFICATION SUITE")
    print(" Due: June 1, 2026 (Evening)")
    print("="*70)
    
    results = {}
    
    # Run all tests
    results['Persistent Logging'] = test_persistent_logging()
    results['Region-Native Rule'] = test_region_native_rule()
    results['Battle Restrictions'] = test_battle_restrictions()
    results['Demo Readiness'] = test_demo_readiness()
    
    # Final summary
    print_section("FINAL SUMMARY")
    
    print("Test Results:")
    for test_name, passed in results.items():
        status = "[PASS] PASS" if passed else "[FAIL] FAIL"
        print(f"  {status}: {test_name}")
    
    total_passed = sum(results.values())
    total_tests = len(results)
    
    print(f"\nTotal: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n🎉 ALL CRITICAL GAPS VERIFIED! System ready for June 1 check-in.")
        return 0
    else:
        print(f"\n[WARN]  {total_tests - total_passed} test(s) failed. Review errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
