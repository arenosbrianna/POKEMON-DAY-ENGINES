"""
Team Engine - Generates optimized Gym Leader teams based on region and type specialization.
Uses Random Forest for Pokemon ranking with F1-Score and Team Balance Score metrics.
"""

import random
import logging
import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from pokeapi_handler import PokeAPIHandler, BulkPokemonLoader
from battle_restrictions import BattleRestrictions, TeamCompositionValidator
from config import TEAM_SIZE, IDEAL_TYPE_COVERAGE, CHALLENGER_ALLOWED_REGIONS

logger = logging.getLogger(__name__)


class TeamEngine:
    """
    Generates balanced, strategic teams for Gym Leaders.
    Considers type specialization, stat distribution, and battle effectiveness.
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
            'f1_scores': [],
            'team_balance_scores': [],
            'teams_generated': 0
        }
    
    def get_type_effectiveness(self) -> Dict:
        """Get type effectiveness data from PokeAPI (dynamically loaded)"""
        if self._type_effectiveness is None:
            self._type_effectiveness = self.api_handler.get_type_effectiveness()
        return self._type_effectiveness
    
    def get_valid_pokemon_for_region(self, region: str) -> List[Dict]:
        """Get all valid Pokemon for a region (filtered for restrictions)."""
        cache_key = f"valid_{region.lower()}"
        
        if cache_key in self._valid_pokemon_cache:
            return self._valid_pokemon_cache[cache_key]
        
        pokemon_ids = self.api_handler.get_pokemon_by_region(region)
        valid_pokemon = []
        
        logger.info(f"Loading {len(pokemon_ids)} Pokemon from {region}...")
        
        for idx, pokemon_id in enumerate(pokemon_ids):
            if idx % 10 == 0:
                logger.debug(f"Processing {idx}/{len(pokemon_ids)}")
            
            pokemon_data = self.api_handler.get_pokemon(pokemon_id)
            species_data = self.api_handler.get_pokemon_species(pokemon_id)
            
            if not pokemon_data or not species_data:
                continue
            
            # Check restrictions
            if not self.restrictions.is_pokemon_allowed(
                pokemon_data.get('name', ''),
                pokemon_data,
                species_data
            ):
                continue
            
            # Extract clean info
            info = self.api_handler.extract_pokemon_info(pokemon_data)
            valid_pokemon.append(info)
        
        self._valid_pokemon_cache[cache_key] = valid_pokemon
        logger.info(f"Found {len(valid_pokemon)} valid Pokemon for {region}")
        return valid_pokemon
    
    def filter_by_type(self, pokemon_list: List[Dict], primary_type: str, 
                       secondary_types: Optional[List[str]] = None) -> List[Dict]:
        """Filter Pokemon list by type specialization."""
        filtered = []
        secondary_types = secondary_types or []
        
        for pokemon in pokemon_list:
            types = pokemon.get('types', [])
            types_lower = [t.lower() for t in types]
            
            # Check if Pokemon matches primary type
            if primary_type.lower() in types_lower:
                filtered.append(pokemon)
            # Or matches secondary types
            elif any(st.lower() in types_lower for st in secondary_types):
                filtered.append(pokemon)
        
        return filtered
    
    def score_pokemon_for_team(self, pokemon: Dict, team_so_far: List[Dict]) -> float:
        """
        Calculate a score for a Pokemon's usefulness in current team.
        Considers stats, type coverage, and team balance.
        """
        score = 0.0
        
        # Base score from stats
        stats = pokemon.get('stats', {})
        base_stat_total = sum(stats.values())
        score += (base_stat_total / 600) * 40  # Normalize to 40 points
        
        # Type coverage bonus
        pokemon_types = set(pokemon.get('types', []))
        team_types = set()
        for p in team_so_far:
            team_types.update(p.get('types', []))
        
        new_types = pokemon_types - team_types
        score += len(new_types) * 10  # 10 points per new type
        
        # Synergy bonus - check if type combination is good
        for p in team_so_far:
            team_type = p.get('types', [None])[0]
            my_type = pokemon.get('types', [None])[0]
            
            if team_type and my_type:
                my_type_lower = my_type.lower()
                team_type_lower = team_type.lower()
                
                # Good coverage bonus
                type_effectiveness = self.get_type_effectiveness()
                effectiveness = type_effectiveness.get(my_type_lower, {})
                if team_type_lower in effectiveness.get('weak_to', []):
                    score += 5  # This Pokemon covers a weakness
        
        # Diversity bonus - avoid too many similar stat distributions
        if len(team_so_far) > 0:
            avg_attack = sum(p.get('stats', {}).get('attack', 0) for p in team_so_far) / len(team_so_far)
            my_attack = stats.get('attack', 0)
            
            if abs(my_attack - avg_attack) > 30:
                score += 5  # Different role in team
        
        return score
    
    def extract_pokemon_features(self, pokemon: Dict) -> List[float]:
        """
        Extract numeric features from Pokemon for clustering and Random Forest.
        Features: [hp, attack, defense, sp_atk, sp_def, speed, type_coverage]
        """
        stats = pokemon.get('stats', {})
        types_count = len(pokemon.get('types', []))
        
        return [
            stats.get('hp', 0),
            stats.get('attack', 0),
            stats.get('defense', 0),
            stats.get('sp_atk', 0),
            stats.get('sp_def', 0),
            stats.get('speed', 0),
            types_count
        ]
    
    def calculate_team_balance_score(self, team: List[Dict]) -> float:
        """
        Calculate Team Balance Score (0-100) measuring team composition quality.
        Considers stat distribution, type coverage, and power distribution.
        
        Returns: Balance score from 0 to 100
        """
        if not team or len(team) == 0:
            return 0.0
        
        score = 0.0
        
        # Type coverage (max 30 points)
        all_types = set()
        for pokemon in team:
            all_types.update([t.lower() for t in pokemon.get('types', [])])
        coverage_score = min(30, len(all_types) * 3)
        score += coverage_score
        
        # Stat diversity (max 35 points)
        stats_arrays = []
        for pokemon in team:
            stats = pokemon.get('stats', {})
            stats_arrays.append([
                stats.get('hp', 0),
                stats.get('attack', 0),
                stats.get('defense', 0),
                stats.get('sp_atk', 0),
                stats.get('sp_def', 0),
                stats.get('speed', 0)
            ])
        
        if stats_arrays:
            stats_array = np.array(stats_arrays)
            # Calculate variance across team for each stat
            variance_per_stat = np.var(stats_array, axis=0).mean()
            diversity_score = min(35, variance_per_stat / 100)
            score += diversity_score
        
        # Power score balance (max 35 points)
        power_score = self.validator.calculate_team_power_score(team)
        # Normalize power score to 35 points (target 350+)
        power_balance = min(35, (power_score / 350) * 35)
        score += power_balance
        
        return round(min(100.0, score), 2)
    
    def rank_pokemon_with_random_forest(self, pokemon_list: List[Dict], 
                                       target_types: List[str],
                                       difficulty: str = 'normal') -> List[Tuple[Dict, float]]:
        """
        Use Random Forest to rank Pokemon by predicted team usefulness.
        Returns: List of (pokemon, importance_score) tuples sorted by importance
        """
        try:
            if len(pokemon_list) < 2:
                return [(p, 1.0) for p in pokemon_list]
            
            # Extract features for each Pokemon
            features = np.array([self.extract_pokemon_features(p) for p in pokemon_list])
            
            # Create binary labels: 1 if Pokemon matches target types, 0 otherwise
            labels = np.array([
                1 if any(t.lower() in [tp.lower() for tp in pokemon_list[i].get('types', [])] 
                         for t in target_types) else 0
                for i in range(len(pokemon_list))
            ])
            
            # If all labels are same, use default scoring
            if len(np.unique(labels)) == 1:
                scores = [(p, self.score_pokemon_for_team(p, [])) for p in pokemon_list]
                return sorted(scores, key=lambda x: x[1], reverse=True)
            
            # Train Random Forest
            self.random_forest_model.fit(features, labels)
            self.model_trained = True
            
            # Calculate F1-Score on training data
            predictions = self.random_forest_model.predict(features)
            current_f1 = f1_score(labels, predictions, zero_division=0)
            self.metrics['f1_scores'].append(current_f1)
            
            logger.debug(f"Random Forest F1-Score: {current_f1:.3f}")
            
            # Get prediction probabilities for ranking
            prob_predictions = self.random_forest_model.predict_proba(features)[:, 1]
            
            # Combine RF probability with rule-based scoring
            scores = []
            for pokemon, pred_score in zip(pokemon_list, prob_predictions):
                combined_score = pred_score * 0.6 + self.score_pokemon_for_team(pokemon, []) * 0.4
                scores.append((pokemon, combined_score))
            
            logger.debug(f"Ranked {len(pokemon_list)} Pokemon using Random Forest")
            return sorted(scores, key=lambda x: x[1], reverse=True)
        
        except Exception as e:
            logger.warning(f"Random Forest ranking failed: {e}. Using default scoring.")
            scores = [(p, self.score_pokemon_for_team(p, [])) for p in pokemon_list]
            return sorted(scores, key=lambda x: x[1], reverse=True)
    
    def generate_team(self, region: str, primary_type: str, 
                     secondary_types: Optional[List[str]] = None,
                     difficulty: str = 'normal',
                     use_random_forest: bool = True) -> Dict:
        """
        Generate a balanced Gym Leader team.
        
        STRICT REGION REQUIREMENT: Team Engine MUST use ONLY Hoenn, Sinnoh, or Galar
        
        Args:
            region: Pokemon region (MUST be hoenn, sinnoh, or galar)
            primary_type: Main type specialization (e.g., 'fire')
            secondary_types: Secondary type focuses (e.g., ['flying', 'dragon'])
            difficulty: 'easy', 'normal', or 'hard'
        
        Returns:
            Dictionary containing team info and composition
        """
        # STRICT REGION VALIDATION
        region_lower = region.lower()
        if region_lower not in CHALLENGER_ALLOWED_REGIONS:
            error_msg = f"Invalid region for Team Engine: '{region}'. Must be one of: {', '.join(sorted(CHALLENGER_ALLOWED_REGIONS))}"
            logger.error(error_msg)
            return {
                'error': error_msg,
                'team': [],
                'valid_regions': sorted(CHALLENGER_ALLOWED_REGIONS),
                'is_valid': False
            }
        
        logger.info(f"Generating {difficulty} {primary_type} team for {region}")
        
        # Get valid Pokemon for region
        valid_pokemon = self.get_valid_pokemon_for_region(region)
        if not valid_pokemon:
            logger.error(f"No valid Pokemon found for {region}")
            return {'error': f'No valid Pokemon found for region {region}', 'team': []}
        
        # Filter by type
        filtered = self.filter_by_type(valid_pokemon, primary_type, secondary_types)
        if len(filtered) < TEAM_SIZE:
            # Fallback: if not enough typed Pokemon, mix in other Pokemon
            logger.warning(f"Only {len(filtered)} Pokemon of type {primary_type}, mixing with others")
            filtered.extend(random.sample(
                [p for p in valid_pokemon if p not in filtered],
                min(TEAM_SIZE - len(filtered), len(valid_pokemon) - len(filtered))
            ))
        
        # Generate team by scoring and selection
        team = []
        remaining_pokemon = filtered.copy()
        
        # Apply Random Forest ranking if enabled
        if use_random_forest and len(remaining_pokemon) > 1:
            ranked_pokemon = self.rank_pokemon_with_random_forest(
                remaining_pokemon, 
                [primary_type] + (secondary_types or []),
                difficulty
            )
            # Use ranked scores
            scores = [(p, score) for p, score in ranked_pokemon if p in remaining_pokemon]
        else:
            # Use default rule-based scoring
            scores = [(p, self.score_pokemon_for_team(p, team)) for p in remaining_pokemon]
        
        while len(team) < TEAM_SIZE and remaining_pokemon:
            if not use_random_forest or len(remaining_pokemon) <= 1:
                # Recalculate scores for remaining Pokemon in rule-based mode
                scores = [(p, self.score_pokemon_for_team(p, team)) for p in remaining_pokemon]
            else:
                # Use pre-ranked scores, filter to remaining Pokemon
                scores = [(p, score) for p, score in scores if p in remaining_pokemon]
            
            scores.sort(key=lambda x: x[1], reverse=True)
            
            if not scores:
                break
            
            # Apply difficulty modifier
            if difficulty == 'easy':
                # Pick from lower-scored Pokemon
                candidate = scores[-min(3, len(scores))]
            elif difficulty == 'hard':
                # Always pick best
                candidate = scores[0]
            else:  # normal
                # Pick from top 3 with some randomness
                top_candidates = scores[:min(3, len(scores))]
                candidate = random.choice(top_candidates)
            
            selected_pokemon, score = candidate
            team.append(selected_pokemon)
            remaining_pokemon.remove(selected_pokemon)
            
            logger.debug(f"Selected {selected_pokemon['name']} (score: {score:.2f})")
        
        # Calculate Team Balance Score
        team_balance = self.calculate_team_balance_score(team)
        self.metrics['team_balance_scores'].append(team_balance)
        self.metrics['teams_generated'] += 1
        
        # Validate team
        is_valid, violations = self.restrictions.validate_team(team)
        
        # Generate team report
        report = {
            'region': region,
            'primary_type': primary_type,
            'secondary_types': secondary_types or [],
            'difficulty': difficulty,
            'team': team,
            'is_valid': is_valid,
            'violations': violations,
            'stats': {
                'power_score': self.validator.calculate_team_power_score(team),
                'type_coverage': self.validator.check_type_coverage(team),
                'stat_balance': self.validator.check_stat_balance(team),
            },
            'ml_metrics': {
                'random_forest_used': use_random_forest,
                'model_trained': self.model_trained,
                'team_balance_score': team_balance,
                'latest_f1_score': self.metrics['f1_scores'][-1] if self.metrics['f1_scores'] else None
            }
        }
        
        logger.info(f"Generated team - Power Score: {report['stats']['power_score']}, Balance Score: {team_balance}")
        return report
    
    def get_metrics(self) -> Dict:
        """
        Get current model performance metrics.
        Returns: {f1_scores, avg_f1, team_balance_scores, avg_balance, teams_generated}
        """
        avg_f1 = sum(self.metrics['f1_scores']) / len(self.metrics['f1_scores']) if self.metrics['f1_scores'] else 0.0
        avg_balance = sum(self.metrics['team_balance_scores']) / len(self.metrics['team_balance_scores']) if self.metrics['team_balance_scores'] else 0.0
        
        return {
            'f1_scores': [round(f, 3) for f in self.metrics['f1_scores']],
            'average_f1_score': round(avg_f1, 3),
            'team_balance_scores': [round(b, 2) for b in self.metrics['team_balance_scores']],
            'average_balance_score': round(avg_balance, 2),
            'teams_generated': self.metrics['teams_generated'],
            'model_trained': self.model_trained
        }


# Predefined Gym Leader specializations
GYM_LEADER_SPECIALIZATIONS = {
    'rock': {'primary': 'rock', 'secondary': ['ground', 'steel']},
    'water': {'primary': 'water', 'secondary': ['ice', 'dragon']},
    'grass': {'primary': 'grass', 'secondary': ['water', 'poison']},
    'fire': {'primary': 'fire', 'secondary': ['flying', 'dragon']},
    'electric': {'primary': 'electric', 'secondary': ['flying', 'steel']},
    'psychic': {'primary': 'psychic', 'secondary': ['fairy', 'ghost']},
    'ghost': {'primary': 'ghost', 'secondary': ['dark', 'psychic']},
    'dark': {'primary': 'dark', 'secondary': ['psychic', 'ghost']},
    'fighting': {'primary': 'fighting', 'secondary': ['rock', 'ground']},
    'flying': {'primary': 'flying', 'secondary': ['grass', 'fighting']},
    'poison': {'primary': 'poison', 'secondary': ['dark', 'bug']},
    'bug': {'primary': 'bug', 'secondary': ['grass', 'dark']},
    'ground': {'primary': 'ground', 'secondary': ['rock', 'water']},
    'ice': {'primary': 'ice', 'secondary': ['water', 'flying']},
    'dragon': {'primary': 'dragon', 'secondary': ['ground', 'flying']},
    'steel': {'primary': 'steel', 'secondary': ['rock', 'ice']},
    'fairy': {'primary': 'fairy', 'secondary': ['psychic', 'fighting']},
}


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    engine = TeamEngine()
    
    # Generate a Fire-type Gym Leader team for Kanto
    team_report = engine.generate_team(
        region='kanto',
        primary_type='fire',
        difficulty='normal'
    )
    
    if not team_report.get('error'):
        print(f"\n=== Gym Leader Team Report ===")
        print(f"Region: {team_report['region'].upper()}")
        print(f"Type: {team_report['primary_type'].upper()}")
        print(f"Power Score: {team_report['stats']['power_score']}/100")
        print(f"\nTeam:")
        for i, pokemon in enumerate(team_report['team'], 1):
            print(f"  {i}. {pokemon['name']} - Types: {', '.join(pokemon['types'])}")
            stats = pokemon['stats']
            print(f"     HP: {stats['hp']} | ATK: {stats['attack']} | DEF: {stats['defense']}")
    else:
        print(f"Error: {team_report['error']}")
