"""
Battle Restrictions Validator - Ensures teams comply with Pokemon Day rules.
Filters Pokemon based on restriction rules, region, and battle format.
"""

from typing import List, Dict, Optional
from config import (
    RESTRICTED_POKEMON_TYPES, PARADOX_POKEMON, RESTRICTED_MECHANICS,
    REGION_GENERATION_MAP, TEAM_SIZE, MIN_TEAM_DIVERSITY
)
import logging

logger = logging.getLogger(__name__)


class BattleRestrictions:
    """
    Manages battle restriction rules for Pokemon Day.
    Ensures teams comply with all rules.
    """
    
    # Forbidden Pokemon from official sources
    FORBIDDEN_POKEMON_NAMES = {
        'articuno', 'zapdos', 'moltres',  # Birds of Kanto
        'mewtwo', 'mew',  # Kanto legendaries
        'raikou', 'entei', 'suicune',  # Johto beasts
        'ho-oh', 'lugia',  # Johto legendaries
        'regirock', 'regice', 'registeel',  # Hoenn regis
        'kyogre', 'groudon', 'rayquaza',  # Hoenn main legendaries
        'jirachi', 'deoxys',  # Hoenn mythicals
        'uxie', 'mesprit', 'azelf',  # Sinnoh lake guardians
        'dialga', 'palkia', 'giratina',  # Sinnoh legendaries
        'phione', 'manaphy', 'darkrai', 'shaymin', 'arceus',  # Sinnoh mythicals
        'victini', 'cobalion', 'terrakion', 'virizion',  # Unova musketeer legendaries
        'tornadus', 'thundurus', 'reshiram', 'zekrom', 'landorus',  # Unova main legendaries
        'kyurem', 'mewtwo',  # Unova additional legendaries
        'keldeo', 'meloetta', 'genesect',  # Unova mythicals
        'xerneas', 'yveltal', 'zygarde',  # Kalos legendaries
        'diancie', 'hoopa', 'volcanion',  # Kalos mythicals
        'type-null', 'silvally',  # Alola artificial legendaries
        'tapu-koko', 'tapu-lele', 'tapu-bulu', 'tapu-fini',  # Alola tapus
        'cosmog', 'cosmoem', 'solgaleo', 'lunala', 'necrozma',  # Alola legendaries
        'magearna', 'marshadow', 'zeraora', 'meltan', 'melmetal',  # Alola mythicals
        'zacian', 'zamazenta', 'eternatus',  # Galar legendaries
        'kubfu', 'urshifu', 'zarude', 'glastrier', 'spectrier',  # Galar mythicals/restricted
        'calyrex', 'pecharunt',  # Galar/Paldea restricted
        'wo-chien', 'chien-pao', 'ting-lu', 'chi-yu',  # Paldea area legendaries
        'koraidon', 'miraidon',  # Paldea main legendaries
    }
    
    def __init__(self):
        self.valid_regions = list(REGION_GENERATION_MAP.keys())
    
    @staticmethod
    def is_legendary_type(species_data: Optional[Dict]) -> bool:
        """Check if Pokemon is legendary."""
        if species_data:
            return species_data.get('is_legendary', False)
        return False
    
    @staticmethod
    def is_mythical_type(species_data: Optional[Dict]) -> bool:
        """Check if Pokemon is mythical."""
        if species_data:
            return species_data.get('is_mythical', False)
        return False
    
    @staticmethod
    def is_paradox_pokemon(pokemon_name: str) -> bool:
        """Check if Pokemon is a Paradox Pokemon (Scarlet/Violet)."""
        pokemon_name_lower = pokemon_name.lower().replace(' ', '-')
        return pokemon_name_lower in PARADOX_POKEMON
    
    @staticmethod
    def has_restricted_form(pokemon_data: Dict) -> bool:
        """Check if Pokemon has restricted forms (Mega, Gigantamax, etc.)."""
        forms = pokemon_data.get('forms', []) if isinstance(pokemon_data, dict) else []
        restricted_keywords = ['mega', 'gigantamax', 'dynamax', 'tera', 'z-move']
        
        for form in forms:
            form_name = form.get('name', '').lower() if isinstance(form, dict) else str(form).lower()
            if any(keyword in form_name for keyword in restricted_keywords):
                return True
        
        return False
    
    def is_pokemon_allowed(self, pokemon_name: str, pokemon_data: Optional[Dict] = None, 
                          species_data: Optional[Dict] = None) -> bool:
        """
        Check if a Pokemon is allowed in Pokemon Day battles.
        Returns True if Pokemon is allowed, False otherwise.
        """
        pokemon_lower = pokemon_name.lower().replace(' ', '-')
        
        # Check forbidden list
        if pokemon_lower in self.FORBIDDEN_POKEMON_NAMES:
            logger.debug(f"Pokemon {pokemon_name} is in forbidden list")
            return False
        
        # Check legendary
        if self.is_legendary_type(species_data):
            logger.debug(f"Pokemon {pokemon_name} is legendary")
            return False
        
        # Check mythical
        if self.is_mythical_type(species_data):
            logger.debug(f"Pokemon {pokemon_name} is mythical")
            return False
        
        # Check paradox
        if self.is_paradox_pokemon(pokemon_name):
            logger.debug(f"Pokemon {pokemon_name} is paradox Pokemon")
            return False
        
        # Check restricted forms
        if pokemon_data and self.has_restricted_form(pokemon_data):
            logger.debug(f"Pokemon {pokemon_name} has restricted forms")
            return False
        
        return True
    
    def validate_team(self, team: List[Dict]) -> tuple[bool, List[str]]:
        """
        Validate entire team for compliance.
        Returns (is_valid, list_of_violations).
        """
        violations = []
        
        # Check team size
        if len(team) != TEAM_SIZE:
            violations.append(f"Team must have exactly {TEAM_SIZE} Pokemon, got {len(team)}")
        
        # Check for duplicates
        pokemon_names = [p.get('name', '') for p in team]
        duplicates = [p for p in pokemon_names if pokemon_names.count(p) > 1]
        if duplicates:
            violations.append(f"Team has duplicate Pokemon: {set(duplicates)}")
        
        # Check type diversity
        all_types = []
        for pokemon in team:
            types = pokemon.get('types', [])
            all_types.extend(types)
        
        unique_types = set(all_types)
        if len(unique_types) < MIN_TEAM_DIVERSITY:
            violations.append(f"Team must have at least {MIN_TEAM_DIVERSITY} different types, got {len(unique_types)}")
        
        # Check each Pokemon
        for pokemon in team:
            name = pokemon.get('name', 'Unknown')
            if not self.is_pokemon_allowed(name, pokemon.get('data'), pokemon.get('species_info')):
                violations.append(f"Pokemon {name} is not allowed in battles")
        
        return len(violations) == 0, violations
    
    def get_valid_pokemon_range(self, region: str) -> Optional[tuple[int, int]]:
        """Get the Pokemon ID range for a valid region."""
        region_lower = region.lower()
        if region_lower in REGION_GENERATION_MAP:
            _, max_id = REGION_GENERATION_MAP[region_lower]
            # Return range based on generation
            gen_num, _ = REGION_GENERATION_MAP[region_lower]
            if gen_num == 1:
                return (1, 151)
            else:
                prev_gen_max = list(REGION_GENERATION_MAP.values())[gen_num - 2][1]
                return (prev_gen_max + 1, max_id)
        return None


class TeamCompositionValidator:
    """Validates team composition for strategic soundness."""
    
    @staticmethod
    def check_type_coverage(team: List[Dict]) -> Dict:
        """Analyze type coverage of a team."""
        coverage = {}
        for pokemon in team:
            types = pokemon.get('types', [])
            for ptype in types:
                if ptype not in coverage:
                    coverage[ptype] = []
                coverage[ptype].append(pokemon.get('name', 'Unknown'))
        
        return coverage
    
    @staticmethod
    def check_stat_balance(team: List[Dict]) -> Dict:
        """Check if team has good stat distribution."""
        balance = {
            'physical_attackers': 0,
            'special_attackers': 0,
            'defenders': 0,
            'mixed': 0
        }
        
        for pokemon in team:
            stats = pokemon.get('stats', {})
            atk = stats.get('attack', 0)
            sp_atk = stats.get('sp_atk', 0)
            defense = stats.get('defense', 0)
            sp_def = stats.get('sp_def', 0)
            
            if atk > sp_atk and atk > 90:
                balance['physical_attackers'] += 1
            elif sp_atk > atk and sp_atk > 90:
                balance['special_attackers'] += 1
            elif defense > 100 or sp_def > 100:
                balance['defenders'] += 1
            else:
                balance['mixed'] += 1
        
        return balance
    
    @staticmethod
    def calculate_team_power_score(team: List[Dict]) -> float:
        """Calculate overall team power/quality score (0-100)."""
        if not team:
            return 0.0
        
        total_stats = 0
        for pokemon in team:
            stats = pokemon.get('stats', {})
            total = sum(stats.values())
            total_stats += total
        
        avg_total = total_stats / len(team)
        power_score = min(100.0, (avg_total / 6) * 10)  # Normalize to 0-100
        
        return round(power_score, 2)


if __name__ == "__main__":
    # Test restrictions
    validator = BattleRestrictions()
    
    # Test with known Pokemon
    test_pokemon = [
        ("Pikachu", None, None),
        ("Mewtwo", None, None),
        ("Charizard", None, None),
    ]
    
    for name, data, species in test_pokemon:
        allowed = validator.is_pokemon_allowed(name, data, species)
        print(f"{name}: {'✓ Allowed' if allowed else '✗ Restricted'}")
