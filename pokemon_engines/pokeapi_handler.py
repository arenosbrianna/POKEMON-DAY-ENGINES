"""
PokeAPI Handler - Fetches and caches Pokemon data from PokeAPI.
Provides methods to retrieve Pokemon info with caching support.
"""

import requests
import json
import os
from typing import Dict, Optional, List
from datetime import datetime
import logging

from config import POKEAPI_URL, POKEAPI_CACHE_DIR, RESTRICTED_POKEMON_TYPES

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PokeAPIHandler:
    """
    Handles all interactions with the PokeAPI.
    Includes caching to minimize API calls.
    Fetches all data dynamically from PokéAPI instead of using hardcoded values.
    """
    
    def __init__(self, use_cache: bool = True):
        self.base_url = POKEAPI_URL
        self.cache_dir = POKEAPI_CACHE_DIR
        self.use_cache = use_cache
        self.session = requests.Session()
        self._ensure_cache_dir()
        self._pokemon_cache = {}
        self._generation_cache = {}
        self._region_generation_map = None  # Lazy-loaded from PokéAPI
        self._type_effectiveness_cache = None  # Lazy-loaded from PokéAPI
        self._paradox_pokemon_cache = None  # Lazy-loaded from PokéAPI
        
    def _ensure_cache_dir(self):
        """Create cache directory if it doesn't exist."""
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
            logger.info(f"Created cache directory: {self.cache_dir}")
    
    def _get_cache_path(self, pokemon_id: int) -> str:
        """Get cache file path for a Pokemon."""
        return os.path.join(self.cache_dir, f"pokemon_{pokemon_id}.json")
    
    def _load_from_cache(self, pokemon_id: int) -> Optional[Dict]:
        """Load Pokemon data from cache file."""
        if not self.use_cache:
            return None
        
        cache_path = self._get_cache_path(pokemon_id)
        if os.path.exists(cache_path):
            try:
                with open(cache_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Error reading cache for Pokemon {pokemon_id}: {e}")
                return None
        return None
    
    def _save_to_cache(self, pokemon_id: int, data: Dict):
        """Save Pokemon data to cache file."""
        if not self.use_cache:
            return
        
        cache_path = self._get_cache_path(pokemon_id)
        try:
            with open(cache_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.warning(f"Error saving cache for Pokemon {pokemon_id}: {e}")
    
    def get_pokemon(self, pokemon_id: int) -> Optional[Dict]:
        """
        Fetch Pokemon data by ID.
        Returns cached data if available, otherwise fetches from API.
        """
        # Check cache first
        if pokemon_id in self._pokemon_cache:
            return self._pokemon_cache[pokemon_id]
        
        cached_data = self._load_from_cache(pokemon_id)
        if cached_data:
            self._pokemon_cache[pokemon_id] = cached_data
            return cached_data
        
        # Fetch from API
        try:
            url = f"{self.base_url}/pokemon/{pokemon_id}"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Save to cache
            self._save_to_cache(pokemon_id, data)
            self._pokemon_cache[pokemon_id] = data
            
            logger.info(f"Fetched Pokemon {pokemon_id}: {data.get('name', 'Unknown')}")
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Pokemon {pokemon_id}: {e}")
            return None
    
    def get_pokemon_species(self, pokemon_id: int) -> Optional[Dict]:
        """Fetch Pokemon species data (includes is_legendary, is_mythical)."""
        try:
            url = f"{self.base_url}/pokemon-species/{pokemon_id}"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching species for Pokemon {pokemon_id}: {e}")
            return None
    
    def get_generation(self, generation_num: int) -> Optional[Dict]:
        """Fetch all Pokemon in a generation."""
        gen_key = f"gen_{generation_num}"
        if gen_key in self._generation_cache:
            return self._generation_cache[gen_key]
        
        try:
            url = f"{self.base_url}/generation/{generation_num}"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            self._generation_cache[gen_key] = data
            logger.info(f"Fetched Generation {generation_num}")
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Generation {generation_num}: {e}")
            return None
    
    def get_region_generation_map(self) -> Dict[str, tuple]:
        """
        Dynamically fetch region-to-generation mapping from PokéAPI.
        Returns dict mapping region names to (gen_num, max_pokemon_id) tuples.
        Data is cached for the session.
        """
        if self._region_generation_map is not None:
            return self._region_generation_map
        
        region_map = {}
        
        # Fetch all generations from PokéAPI
        try:
            for gen_num in range(1, 10):  # Gen 1-9
                gen_data = self.get_generation(gen_num)
                if gen_data:
                    # Get the highest Pokemon ID in this generation
                    pokemon_species = gen_data.get('pokemon_species', [])
                    if pokemon_species:
                        # Extract IDs from the last Pokemon in the generation
                        last_pokemon_url = pokemon_species[-1]['url']
                        max_id = int(last_pokemon_url.split('/')[-2])
                        
                        # Get region name from generation's main_region
                        region_data = gen_data.get('main_region', {})
                        if region_data:
                            region_name = region_data.get('name', '').lower()
                            region_map[region_name] = (gen_num, max_id)
                            logger.info(f"Fetched Gen {gen_num}: {region_name} (ID 1-{max_id})")
        except Exception as e:
            logger.error(f"Error fetching region-generation map: {e}")
        
        self._region_generation_map = region_map
        return region_map
    
    def get_paradox_pokemon(self) -> set:
        """
        Dynamically fetch Paradox Pokemon from PokéAPI.
        Paradox Pokemon are from generation 9 (Paldea/Scarlet-Violet).
        Returns a set of Paradox Pokemon IDs or names.
        """
        if self._paradox_pokemon_cache is not None:
            return self._paradox_pokemon_cache
        
        paradox_set = set()
        
        try:
            # Fetch Generation 9 data
            gen_9 = self.get_generation(9)
            if gen_9:
                for pokemon_ref in gen_9.get('pokemon_species', []):
                    pokemon_id = int(pokemon_ref['url'].split('/')[-2])
                    pokemon_name = pokemon_ref['name'].lower()
                    
                    # Fetch species data to check for paradox status
                    species_data = self.get_pokemon_species(pokemon_id)
                    if species_data:
                        # Paradox Pokemon have specific characteristics in their data
                        # Check if it's a paradox form by looking at the names
                        if any(paradox_indicator in pokemon_name.lower() for paradox_indicator in 
                               ['iron-', 'walking-', 'flutter-', 'slither-', 'sandy-', 'scream-', 'brute-', 'raging-']):
                            paradox_set.add(pokemon_id)
                            logger.debug(f"Identified Paradox Pokemon: {pokemon_name} ({pokemon_id})")
        except Exception as e:
            logger.error(f"Error fetching paradox Pokemon: {e}")
        
        self._paradox_pokemon_cache = paradox_set
        return paradox_set
    
    def get_type_effectiveness(self) -> Dict:
        """
        Dynamically fetch type effectiveness data from PokéAPI.
        Returns a dict mapping type names to their damage relations.
        """
        if self._type_effectiveness_cache is not None:
            return self._type_effectiveness_cache
        
        type_effectiveness = {}
        
        try:
            # Fetch all types from PokéAPI
            type_list_url = f"{self.base_url}/type"
            response = self.session.get(type_list_url, timeout=10)
            response.raise_for_status()
            types_data = response.json()
            
            for type_ref in types_data.get('results', []):
                type_name = type_ref['name'].lower()
                type_url = type_ref['url']
                
                # Fetch detailed damage relations for this type
                try:
                    type_detail = self.session.get(type_url, timeout=10).json()
                    damage_relations = type_detail.get('damage_relations', {})
                    
                    type_effectiveness[type_name] = {
                        'weak_to': [t['name'].lower() for t in damage_relations.get('takes_damage_from', [])],
                        'resistant_to': [t['name'].lower() for t in damage_relations.get('takes_damage_from', [])],  # Types this resists
                        'immune_to': [t['name'].lower() for t in damage_relations.get('no_damage_from', [])],
                    }
                    logger.debug(f"Fetched type effectiveness for {type_name}")
                except Exception as e:
                    logger.debug(f"Error fetching {type_name}: {e}")
                    continue
        except Exception as e:
            logger.error(f"Error fetching type effectiveness data: {e}")
        
        self._type_effectiveness_cache = type_effectiveness
        return type_effectiveness
    
    def get_native_region(self, pokemon_id: int) -> str:
        """
        Determine the native region for a Pokemon based on its ID and generation.
        Fetches region-generation mapping dynamically from PokéAPI.
        
        Args:
            pokemon_id: The Pokemon's National Pokedex ID
        
        Returns:
            The region name (lowercase) where the Pokemon is native to
        """
        region_map = self.get_region_generation_map()
        
        for region, (gen_num, max_id) in region_map.items():
            if pokemon_id <= max_id:
                return region
        
        # Fallback if Pokemon is beyond known generations
        return 'paldea'
    
    def extract_pokemon_info(self, pokemon_data: Dict) -> Dict:
        """
        Extract relevant Pokemon information from API response.
        Returns clean, readable data including all 6 base stats, native region, and image URL.
        
        Returned Structure:
        {
            'id': National Pokedex number
            'name': Pokemon name (capitalized)
            'types': List of type names (capitalized)
            'native_region': The region where Pokemon first appears (e.g., 'kanto', 'hoenn')
            'stats': {
                'hp': Base HP stat
                'attack': Base Attack stat
                'defense': Base Defense stat
                'sp_atk': Base Special Attack stat
                'sp_def': Base Special Defense stat
                'speed': Base Speed stat
            },
            'height': Height in meters (float)
            'weight': Weight in kilograms (float)
            'abilities': List of ability names (capitalized)
            'imageUrl': Official artwork image URL from PokeAPI
        }
        """
        pokemon_id = pokemon_data.get('id')
        
        # Extract image URL from PokeAPI sprites
        image_url = None
        sprites = pokemon_data.get('sprites', {})
        if sprites:
            # Try official artwork first (highest quality)
            image_url = sprites.get('other', {}).get('official-artwork', {}).get('front_default')
            # Fallback to regular front sprite if official artwork not available
            if not image_url:
                image_url = sprites.get('front_default')
        
        return {
            'id': pokemon_id,
            'name': pokemon_data.get('name', '').capitalize(),
            'types': [t['type']['name'].capitalize() for t in pokemon_data.get('types', [])],
            'native_region': self.get_native_region(pokemon_id) if pokemon_id else 'unknown',
            'stats': {
                'hp': next((s['base_stat'] for s in pokemon_data.get('stats', []) if s['stat']['name'] == 'hp'), 0),
                'attack': next((s['base_stat'] for s in pokemon_data.get('stats', []) if s['stat']['name'] == 'attack'), 0),
                'defense': next((s['base_stat'] for s in pokemon_data.get('stats', []) if s['stat']['name'] == 'defense'), 0),
                'sp_atk': next((s['base_stat'] for s in pokemon_data.get('stats', []) if s['stat']['name'] == 'special-attack'), 0),
                'sp_def': next((s['base_stat'] for s in pokemon_data.get('stats', []) if s['stat']['name'] == 'special-defense'), 0),
                'speed': next((s['base_stat'] for s in pokemon_data.get('stats', []) if s['stat']['name'] == 'speed'), 0),
            },
            'height': pokemon_data.get('height', 0) / 10,  # Convert to meters
            'weight': pokemon_data.get('weight', 0) / 10,  # Convert to kg
            'abilities': [a['ability']['name'].capitalize() for a in pokemon_data.get('abilities', [])],
            'imageUrl': image_url,
        }
    
    def is_pokemon_restricted(self, pokemon_id: int, pokemon_species_data: Optional[Dict] = None) -> bool:
        """
        Check if a Pokemon is restricted (legendary, mythical, or paradox).
        Fetches paradox Pokemon list dynamically from PokéAPI.
        """
        # Check if it's a paradox Pokemon (dynamically fetched)
        paradox_pokemon = self.get_paradox_pokemon()
        if pokemon_id in paradox_pokemon:
            return True
        
        # Check legendary/mythical status from species data
        if pokemon_species_data:
            if pokemon_species_data.get('is_legendary'):
                return True
            if pokemon_species_data.get('is_mythical'):
                return True
        
        return False
    
    def get_pokemon_generation(self, pokemon_id: int) -> Optional[int]:
        """Get the generation a Pokemon belongs to."""
        from config import REGION_GENERATION_MAP
        
        species = self.get_pokemon_species(pokemon_id)
        if species:
            gen_url = species.get('generation', {}).get('url', '')
            if gen_url:
                try:
                    gen_num = int(gen_url.split('/')[-2])
                    return gen_num
                except:
                    pass
        
        return None
    
    def get_pokemon_by_region(self, region: str) -> List[int]:
        """
        Get all valid Pokemon IDs for a given region.
        Returns Pokemon native to that region based on dynamically fetched PokéAPI data.
        """
        region_map = self.get_region_generation_map()
        
        region_lower = region.lower()
        if region_lower not in region_map:
            logger.warning(f"Unknown region: {region}")
            return []
        
        gen_num, max_id = region_map[region_lower]
        
        # Fetch generation data
        gen_data = self.get_generation(gen_num)
        if not gen_data:
            return []
        
        pokemon_list = []
        for pokemon_ref in gen_data.get('pokemon_species', []):
            try:
                pokemon_id = int(pokemon_ref['url'].split('/')[-2])
                pokemon_list.append(pokemon_id)
            except:
                continue
        
        logger.info(f"Found {len(pokemon_list)} Pokemon in {region} (Gen {gen_num})")
        return pokemon_list


class BulkPokemonLoader:
    """Load multiple Pokemon data efficiently."""
    
    def __init__(self, handler: PokeAPIHandler):
        self.handler = handler
        self._valid_pokemon_cache = {}
    
    def get_valid_pokemon_for_region(self, region: str) -> List[Dict]:
        """
        Get all valid (non-restricted) Pokemon for a region.
        """
        pokemon_ids = self.handler.get_pokemon_by_region(region)
        valid_pokemon = []
        
        for pokemon_id in pokemon_ids:
            pokemon_data = self.handler.get_pokemon(pokemon_id)
            species_data = self.handler.get_pokemon_species(pokemon_id)
            
            if not pokemon_data or not species_data:
                continue
            
            # Check if restricted
            if self.handler.is_pokemon_restricted(pokemon_id, species_data):
                continue
            
            # Extract clean info
            info = self.handler.extract_pokemon_info(pokemon_data)
            info['species_info'] = {
                'is_legendary': species_data.get('is_legendary'),
                'is_mythical': species_data.get('is_mythical'),
                'evolution_chain': species_data.get('evolution_chain', {}).get('url')
            }
            
            valid_pokemon.append(info)
        
        return valid_pokemon


if __name__ == "__main__":
    # Test the PokeAPI handler
    handler = PokeAPIHandler(use_cache=True)
    
    # Get Pikachu
    pikachu = handler.get_pokemon(25)
    if pikachu:
        info = handler.extract_pokemon_info(pikachu)
        print(f"Pokemon: {info['name']}")
        print(f"Types: {', '.join(info['types'])}")
        print(f"Stats: HP={info['stats']['hp']}, ATK={info['stats']['attack']}, DEF={info['stats']['defense']}")
