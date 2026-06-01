"""
Configuration file for Pokemon Engines.
Stores API endpoints, restricted Pokemon, and other settings.
"""

import os
from typing import Set, Dict

# PokeAPI Configuration
POKEAPI_URL = "https://pokeapi.co/api/v2"
POKEAPI_CACHE_DIR = "pokemon_data_cache"

# Battle Restrictions - These Pokemon/mechanics are NOT allowed
RESTRICTED_POKEMON_TYPES = {
    'legendary',
    'mythical'
}

# Paradox Pokemon (Scarlet/Violet)
PARADOX_POKEMON = {
    'walking-wake', 'iron-leaves', 'iron-moth', 'iron-treads', 'iron-bundle',
    'iron-hands', 'iron-jugulis', 'iron-thorax', 'iron-valiant', 'iron-will',
    'flutter-mane', 'slither-wing', 'sandy-shocks', 'scream-tail', 'brute-bonnet',
    'raging-bolt', 'iron-crown', 'pecharunt'
}

# Restricted Forms/Mechanics
RESTRICTED_MECHANICS = {
    'mega-evolution',
    'gigantamax',
    'dynamax',
    'z-move',
    'terastallization'
}

# Region to Generation Mapping
REGION_GENERATION_MAP = {
    'kanto': (1, 151),           # Gen 1: Pokemon 1-151
    'johto': (2, 251),           # Gen 2: Pokemon 1-251
    'hoenn': (3, 386),           # Gen 3: Pokemon 1-386
    'sinnoh': (4, 493),          # Gen 4: Pokemon 1-493
    'unova': (5, 649),           # Gen 5: Pokemon 1-649
    'kalos': (6, 721),           # Gen 6: Pokemon 1-721
    'alola': (7, 807),           # Gen 7: Pokemon 1-807
    'galar': (8, 898),           # Gen 8: Pokemon 1-898
    'paldea': (9, 1025)          # Gen 9: Pokemon 1-1025
}

# Type Effectiveness Chart (simplified for decision making)
TYPE_EFFECTIVENESS = {
    'normal': {'weak_to': ['fighting'], 'resistant_to': [], 'immune_to': ['ghost']},
    'fire': {'weak_to': ['water', 'ground', 'rock'], 'resistant_to': ['fire', 'grass', 'ice', 'bug', 'steel', 'fairy'], 'immune_to': []},
    'water': {'weak_to': ['electric', 'grass'], 'resistant_to': ['water', 'ice', 'steel'], 'immune_to': []},
    'electric': {'weak_to': ['ground'], 'resistant_to': ['flying', 'steel'], 'immune_to': []},
    'grass': {'weak_to': ['fire', 'ice', 'poison', 'flying', 'bug'], 'resistant_to': ['ground', 'water', 'grass'], 'immune_to': []},
    'ice': {'weak_to': ['fire', 'fighting', 'rock', 'steel'], 'resistant_to': ['ice'], 'immune_to': []},
    'fighting': {'weak_to': ['flying', 'psychic', 'fairy'], 'resistant_to': ['rock', 'bug', 'dark'], 'immune_to': []},
    'poison': {'weak_to': ['ground', 'psychic'], 'resistant_to': ['fighting', 'poison', 'bug', 'grass'], 'immune_to': []},
    'ground': {'weak_to': ['water', 'grass', 'ice'], 'resistant_to': ['poison', 'rock'], 'immune_to': ['electric']},
    'flying': {'weak_to': ['electric', 'ice', 'rock'], 'resistant_to': ['fighting', 'bug', 'grass'], 'immune_to': []},
    'psychic': {'weak_to': ['bug', 'ghost', 'dark'], 'resistant_to': ['fighting', 'psychic'], 'immune_to': []},
    'bug': {'weak_to': ['fire', 'flying', 'rock'], 'resistant_to': ['fighting', 'ground', 'grass'], 'immune_to': []},
    'rock': {'weak_to': ['water', 'grass', 'fighting', 'ground', 'steel'], 'resistant_to': ['normal', 'flying', 'poison', 'fire'], 'immune_to': []},
    'ghost': {'weak_to': ['ghost', 'dark'], 'resistant_to': ['poison', 'bug'], 'immune_to': ['normal', 'fighting']},
    'dragon': {'weak_to': ['ice', 'dragon', 'fairy'], 'resistant_to': ['fire', 'water', 'grass', 'electric'], 'immune_to': []},
    'dark': {'weak_to': ['fighting', 'bug', 'fairy'], 'resistant_to': ['ghost', 'dark'], 'immune_to': ['psychic']},
    'steel': {'weak_to': ['fire', 'fighting', 'ground'], 'resistant_to': ['normal', 'flying', 'rock', 'bug', 'steel', 'grass', 'psychic', 'ice', 'dragon', 'fairy'], 'immune_to': ['poison']},
    'fairy': {'weak_to': ['poison', 'steel'], 'resistant_to': ['fighting', 'bug', 'dark'], 'immune_to': []}
}

# Pokemon Stats Guidelines for Team Balance
STAT_CATEGORIES = {
    'physical_attacker': {'attack': (100, 200), 'defense': (40, 120), 'sp_atk': (0, 100)},
    'special_attacker': {'sp_atk': (100, 200), 'sp_def': (40, 120), 'attack': (0, 100)},
    'tank': {'defense': (100, 150), 'hp': (80, 150), 'attack': (0, 100)},
    'mixed': {'attack': (60, 120), 'sp_atk': (60, 120), 'speed': (50, 120)},
    'lead': {'speed': (100, 200), 'hp': (40, 100)}
}

# Team Composition Rules
TEAM_SIZE = 6
MIN_TEAM_DIVERSITY = 3  # Minimum different types in a team
IDEAL_TYPE_COVERAGE = ['fire', 'water', 'grass', 'electric', 'flying', 'ground']

# Challenger Selection Engine - STRICT REGION REQUIREMENT
# The Challenger Selection Engine MUST ONLY use these three regions
CHALLENGER_ALLOWED_REGIONS = {'hoenn', 'sinnoh', 'galar'}
CHALLENGER_REGIONS_DESCRIPTION = {
    'hoenn': 'Gen 3 (Pokemon 1-386)',
    'sinnoh': 'Gen 4 (Pokemon 1-493)',
    'galar': 'Gen 8 (Pokemon 1-898)'
}

# Logging Configuration
ENABLE_BATTLE_LOGGING = True
LOG_DIR = "battle_logs"
PREDICTIONS_LOG_FILE = "predictions.json"
RESULTS_LOG_FILE = "battle_results.json"
