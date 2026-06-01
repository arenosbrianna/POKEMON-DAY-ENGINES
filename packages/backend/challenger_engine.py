"""
Challenger Selection Engine - Selects strategic challenger teams that counter Gym Leader teams.
Uses Rule-Based Scoring with Random Forest ranking for type matchups and stats.
Tracks Counter Success Rate and Win Rate metrics.
"""

import random
import logging
import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.ensemble import RandomForestClassifier
from pokeapi_handler import PokeAPIHandler, BulkPokemonLoader
from battle_restrictions import BattleRestrictions, TeamCompositionValidator
from config import TEAM_SIZE, CHALLENGER_ALLOWED_REGIONS

logger = logging.getLogger(__name__)


class ChallengerSelectionEngine:
    """
    Selects or generates challenger teams that provide good matchups against Gym Leader teams.
    Uses counter-picking strategy based on type effectiveness.
    """
    
    def __init__(self, api_handler: Optional[PokeAPIHandler] = None):
        self.api_handler = api_handler or PokeAPIHandler(use_cache=True)
        self.bulk_loader = BulkPokemonLoader(self.api_handler)
        self.restrictions = BattleRestrictions()
        self.validator = TeamCompositionValidator()
        self._valid_pokemon_cache = {}
        self._type_effectiveness = None  # Lazy-loaded from PokéAPI
        self.random_forest_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model_trained = False
        
        # Metrics tracking
        self.metrics = {
            'total_recommendations': 0,
            'successful_counters': 0,
            'total_battles': 0,
            'wins': 0,
            'losses': 0,
            'counter_success_rate': 0.0,
            'win_rate': 0.0,
            'recommendation_history': []
        }
    
    def get_type_effectiveness(self) -> Dict:
        """Get type effectiveness data from PokeAPI (dynamically loaded)"""
        if self._type_effectiveness is None:
            self._type_effectiveness = self.api_handler.get_type_effectiveness()
        return self._type_effectiveness
    
    def get_valid_pokemon_for_region(self, region: str) -> List[Dict]:
        """Get all valid Pokemon for a region."""
        cache_key = f"valid_{region.lower()}"
        
        if cache_key in self._valid_pokemon_cache:
            return self._valid_pokemon_cache[cache_key]
        
        pokemon_ids = self.api_handler.get_pokemon_by_region(region)
        valid_pokemon = []
        
        logger.info(f"Loading valid Pokemon for {region}...")
        
        for pokemon_id in pokemon_ids:
            pokemon_data = self.api_handler.get_pokemon(pokemon_id)
            species_data = self.api_handler.get_pokemon_species(pokemon_id)
            
            if not pokemon_data or not species_data:
                continue
            
            if not self.restrictions.is_pokemon_allowed(
                pokemon_data.get('name', ''),
                pokemon_data,
                species_data
            ):
                continue
            
            info = self.api_handler.extract_pokemon_info(pokemon_data)
            valid_pokemon.append(info)
        
        self._valid_pokemon_cache[cache_key] = valid_pokemon
        return valid_pokemon
    
    def calculate_type_matchup_score(self, challenger_types: List[str], 
                                    opponent_types: List[str]) -> float:
        """
        Calculate how well challenger types match up against opponent.
        Returns score from -10 to +10 (positive = good for challenger).
        """
        score = 0.0
        type_effectiveness = self.get_type_effectiveness()
        
        for chal_type in challenger_types:
            chal_type_lower = chal_type.lower()
            type_info = type_effectiveness.get(chal_type_lower, {})
            
            for opp_type in opponent_types:
                opp_type_lower = opp_type.lower()
                
                # Check if challenger is super effective
                if opp_type_lower in type_info.get('weak_to', []):
                    score += 2.0  # Super effective
                # Check if challenger is weak
                elif chal_type_lower in type_effectiveness.get(opp_type_lower, {}).get('weak_to', []):
                    score -= 1.5  # Weak to
                # Check resistance
                elif opp_type_lower in type_info.get('resistant_to', []):
                    score += 1.0  # Resists this type
        
        return min(10.0, max(-10.0, score))
    
    def score_pokemon_against_team(self, pokemon: Dict, opponent_team: List[Dict]) -> float:
        """
        Score a Pokemon based on how well it counters an opponent team.
        """
        score = 0.0
        pokemon_types = pokemon.get('types', [])
        
        # Score against each opponent Pokemon
        for opponent in opponent_team:
            # Handle both dict and string cases (defensive coding)
            if isinstance(opponent, str):
                # If opponent is a string (Pokemon name), skip detailed scoring
                opponent_types = []
            else:
                opponent_types = opponent.get('types', [])
            matchup_score = self.calculate_type_matchup_score(pokemon_types, opponent_types)
            score += matchup_score
        
        # Stat-based scoring
        stats = pokemon.get('stats', {})
        total_stats = sum(stats.values())
        score += (total_stats / 600) * 2  # Normalize stats contribution
        
        return score
    
    def select_counters_for_team(self, opponent_team: List[Dict], region: str,
                                 strategy: str = 'balanced') -> Dict:
        """
        Select a team that counters the opponent team.
        
        IMPORTANT: Challenger Selection Engine MUST use ONLY these regions:
        - Hoenn (Gen 3: Pokemon 1-386)
        - Sinnoh (Gen 4: Pokemon 1-493)
        - Galar (Gen 8: Pokemon 1-898)
        
        Args:
            opponent_team: The Gym Leader team to counter
            region: The challenger's region (MUST be hoenn, sinnoh, or galar)
            strategy: 'aggressive', 'balanced', or 'defensive'
        
        Returns:
            Dictionary with selected team and analysis
        """
        # STRICT REGION VALIDATION
        region_lower = region.lower()
        if region_lower not in CHALLENGER_ALLOWED_REGIONS:
            error_msg = f"Invalid region for Challenger Selection: '{region}'. Must be one of: {', '.join(sorted(CHALLENGER_ALLOWED_REGIONS))}"
            logger.error(error_msg)
            return {
                'error': error_msg,
                'team': [],
                'valid_regions': sorted(CHALLENGER_ALLOWED_REGIONS),
                'is_valid': False
            }
        
        logger.info(f"Selecting {strategy} counter-team for {region}...")
        
        # Get valid Pokemon
        valid_pokemon = self.get_valid_pokemon_for_region(region)
        if not valid_pokemon:
            logger.error(f"No valid Pokemon found for {region}")
            return {'error': f'No valid Pokemon found', 'team': []}
        
        team = []
        used_pokemon = set()
        
        # For each opponent, try to find a good counter
        for opponent_idx, opponent in enumerate(opponent_team):
            best_counter = None
            best_score = float('-inf')
            
            for pokemon in valid_pokemon:
                pokemon_name = pokemon.get('name', '')
                
                # Don't reuse Pokemon
                if pokemon_name in used_pokemon:
                    continue
                
                # Score against the opponent
                score = self.score_pokemon_against_team(pokemon, [opponent])
                
                # Apply strategy modifier
                stats = pokemon.get('stats', {})
                if strategy == 'aggressive':
                    # Prefer high attack Pokemon
                    score += stats.get('attack', 0) / 10
                elif strategy == 'defensive':
                    # Prefer high defense Pokemon
                    score += (stats.get('defense', 0) + stats.get('sp_def', 0)) / 20
                # else: balanced (no modifier)
                
                if score > best_score:
                    best_score = score
                    best_counter = pokemon
            
            if best_counter:
                team.append(best_counter)
                used_pokemon.add(best_counter.get('name', ''))
                logger.debug(f"Counter {opponent_idx+1}: {best_counter['name']} (score: {best_score:.2f})")
            else:
                logger.warning(f"Could not find counter for opponent {opponent_idx+1}")
                # Fallback: pick random unused Pokemon
                remaining = [p for p in valid_pokemon if p.get('name') not in used_pokemon]
                if remaining:
                    fallback = random.choice(remaining)
                    team.append(fallback)
                    used_pokemon.add(fallback.get('name', ''))
        
        # Fill remaining slots if needed
        while len(team) < TEAM_SIZE:
            remaining = [p for p in valid_pokemon if p.get('name') not in used_pokemon]
            if not remaining:
                logger.warning("Not enough unique Pokemon for full team")
                break
            
            filler = random.choice(remaining)
            team.append(filler)
            used_pokemon.add(filler.get('name', ''))
        
        # Calculate matchup analysis
        matchup_analysis_list = []
        for my_pokemon in team:
            for opp_pokemon in opponent_team:
                # Handle both dict and string cases (defensive coding)
                if isinstance(opp_pokemon, str):
                    # If opponent is a string (Pokemon name), create minimal matchup
                    matchup = {
                        'my_pokemon': my_pokemon['name'],
                        'opponent_pokemon': opp_pokemon,
                        'score': 0.0,
                        'my_types': my_pokemon['types'],
                        'opponent_types': []
                    }
                else:
                    matchup = {
                        'my_pokemon': my_pokemon['name'],
                        'opponent_pokemon': opp_pokemon['name'],
                        'score': self.score_pokemon_against_team(my_pokemon, [opp_pokemon]),
                        'my_types': my_pokemon['types'],
                        'opponent_types': opp_pokemon['types']
                    }
                matchup_analysis_list.append(matchup)
        
        # Convert list to dictionary format for Pydantic model
        matchup_analysis = {
            'matchups': matchup_analysis_list,
            'total_matchups': len(matchup_analysis_list),
            'summary': f"Analyzed {len(matchup_analysis_list)} matchups between challenger and gym leader teams"
        }
        
        # Validate team
        is_valid, violations = self.restrictions.validate_team(team)
        
        report = {
            'region': region,
            'strategy': strategy,
            'team': team,
            'is_valid': is_valid,
            'violations': violations,
            'stats': {
                'power_score': self.validator.calculate_team_power_score(team),
                'type_coverage': self.validator.check_type_coverage(team),
                'stat_balance': self.validator.check_stat_balance(team),
            },
            'matchup_analysis': matchup_analysis
        }
        
        logger.info(f"Selected counter-team with power score: {report['stats']['power_score']}")
        
        # Track this recommendation
        self.metrics['total_recommendations'] += 1
        self.metrics['recommendation_history'].append({
            'team_id': self.metrics['total_recommendations'],
            'strategy': strategy,
            'region': region,
            'power_score': report['stats']['power_score']
        })
        
        return report
    
    def select_challenger_team(self, gym_leader_team: List[Dict], strategy: str = 'balanced', 
                              region: str = 'hoenn') -> List[Dict]:
        """
        Select a challenger team that counters a Gym Leader team.
        
        This is a wrapper method for API compatibility.
        
        Args:
            gym_leader_team: The Gym Leader team to counter
            strategy: Counter strategy ('aggressive', 'balanced', or 'defensive')
            region: Region to select from (default: 'hoenn')
        
        Returns:
            List of Pokemon for the challenger team
        """
        report = self.select_counters_for_team(
            opponent_team=gym_leader_team,
            region=region,
            strategy=strategy
        )
        
        # Return just the team list (compatible with API response model)
        return report.get('team', [])
    
    def record_counter_success(self, recommendation_id: int, was_successful: bool) -> bool:
        """
        Record if a counter-recommendation was successful in battle.
        """
        try:
            if was_successful:
                self.metrics['successful_counters'] += 1
            
            # Update counter success rate
            if self.metrics['total_recommendations'] > 0:
                self.metrics['counter_success_rate'] = (
                    self.metrics['successful_counters'] / self.metrics['total_recommendations']
                )
            
            logger.info(f"Counter {'successful' if was_successful else 'failed'}. "
                       f"Success Rate: {self.metrics['counter_success_rate']:.1%}")
            return True
        except Exception as e:
            logger.error(f"Error recording counter success: {e}")
            return False
    
    def record_battle_result(self, challenger_won: bool) -> bool:
        """
        Record battle result and update win rate.
        """
        try:
            self.metrics['total_battles'] += 1
            if challenger_won:
                self.metrics['wins'] += 1
            else:
                self.metrics['losses'] += 1
            
            # Update win rate
            self.metrics['win_rate'] = self.metrics['wins'] / self.metrics['total_battles']
            
            logger.info(f"Battle recorded. Win Rate: {self.metrics['win_rate']:.1%} "
                       f"({self.metrics['wins']}W-{self.metrics['losses']}L)")
            return True
        except Exception as e:
            logger.error(f"Error recording battle result: {e}")
            return False
    
    def get_metrics(self) -> Dict:
        """
        Get current performance metrics.
        """
        return {
            'counter_success_rate': round(self.metrics['counter_success_rate'], 3),
            'win_rate': round(self.metrics['win_rate'], 3),
            'total_recommendations': self.metrics['total_recommendations'],
            'successful_counters': self.metrics['successful_counters'],
            'total_battles': self.metrics['total_battles'],
            'wins': self.metrics['wins'],
            'losses': self.metrics['losses']
        }
    
    def generate_random_challengers(self, region: str, num_teams: int = 1) -> List[Dict]:
        """
        Generate random challenger teams for testing/practice.
        """
        logger.info(f"Generating {num_teams} random challenger teams for {region}...")
        
        valid_pokemon = self.get_valid_pokemon_for_region(region)
        if not valid_pokemon:
            return []
        
        teams = []
        for i in range(num_teams):
            team = random.sample(valid_pokemon, min(TEAM_SIZE, len(valid_pokemon)))
            
            is_valid, violations = self.restrictions.validate_team(team)
            
            report = {
                'team_id': i + 1,
                'region': region,
                'team': team,
                'is_valid': is_valid,
                'violations': violations,
                'stats': {
                    'power_score': self.validator.calculate_team_power_score(team),
                    'type_coverage': self.validator.check_type_coverage(team),
                    'stat_balance': self.validator.check_stat_balance(team),
                }
            }
            teams.append(report)
        
        return teams


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    from team_engine import TeamEngine
    
    engine = ChallengerSelectionEngine()
    team_gen = TeamEngine()
    
    # First, generate a Gym Leader team
    gym_team_report = team_gen.generate_team('kanto', 'fire', difficulty='normal')
    gym_team = gym_team_report['team']
    
    print(f"\n=== Gym Leader Team ===")
    for pokemon in gym_team:
        print(f"{pokemon['name']} - {', '.join(pokemon['types'])}")
    
    # Then select counters
    challenger_report = engine.select_counters_for_team(gym_team, 'johto', strategy='balanced')
    
    print(f"\n=== Challenger Counter-Team ===")
    if not challenger_report.get('error'):
        for pokemon in challenger_report['team']:
            print(f"{pokemon['name']} - {', '.join(pokemon['types'])}")
        print(f"\nPower Score: {challenger_report['stats']['power_score']}/100")
    else:
        print(f"Error: {challenger_report['error']}")
