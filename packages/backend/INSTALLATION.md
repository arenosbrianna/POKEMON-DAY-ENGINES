# Pokemon Engines - Requirements & Installation

## System Requirements

- **Python Version:** 3.8 or higher
- **Operating System:** Windows, macOS, or Linux
- **Memory:** Minimum 512 MB (recommended 2 GB for caching)
- **Storage:** 100 MB (for cache and logs)
- **Internet Connection:** Required for first-time PokeAPI data fetching

## Python Dependencies

```
requests>=2.28.0
```

## Installation Steps

### 1. Install Python (if not already installed)

**Windows:**
- Download from https://www.python.org/downloads/
- Run installer and check "Add Python to PATH"
- Verify: `python --version`

**macOS:**
```bash
brew install python3
```

**Linux:**
```bash
sudo apt-get install python3
```

### 2. Install Dependencies

Navigate to project directory:
```bash
cd c:\Users\Brianna\Desktop\POKEMON DAY\pokemon_engines
```

Install required packages:
```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install requests>=2.28.0
```

### 3. Create Necessary Directories

```bash
mkdir pokemon_data_cache battle_logs outputs
```

Or on PowerShell:
```powershell
New-Item -ItemType Directory -Path "pokemon_data_cache", "battle_logs", "outputs" -Force
```

### 4. Verify Installation

Test that all modules can be imported:
```bash
python -c "import team_engine; import challenger_engine; import prediction_engine; print('✅ All modules loaded successfully!')"
```

## Quick Start

### Example 1: Generate Team (5 minutes)

```bash
python main.py team-gen --region kanto --type fire --difficulty normal
```

### Example 2: Full Battle Pipeline (15 minutes)

```bash
# Generate Gym Leader team
python main.py team-gen --region kanto --type fire --difficulty hard

# Generate counter team
python main.py counter-pick --region johto --gym-file outputs/gym_team_fire_kanto.json --strategy balanced

# Predict battle
python main.py predict \
  --gym-file outputs/gym_team_fire_kanto.json \
  --challenger-file outputs/challenger_team_johto_balanced.json

# View analytics
python main.py analytics
```

## Environment Variables (Optional)

Create `.env` file in project root:

```
POKEAPI_CACHE_DIR=pokemon_data_cache
BATTLE_LOG_DIR=battle_logs
```

## Configuration

### Adjust Settings in config.py

**Change cache behavior:**
```python
# config.py
POKEAPI_CACHE_DIR = "pokemon_data_cache"  # Change cache location
```

**Modify team size:**
```python
TEAM_SIZE = 6  # Standard, don't change for Showdown
```

**Adjust type effectiveness:**
```python
# Edit TYPE_EFFECTIVENESS dictionary to customize matchups
```

## Troubleshooting Installation

### Error: "No module named 'requests'"

**Solution:**
```bash
pip install --upgrade pip
pip install requests
```

### Error: "PokeAPI timeout"

**Solution - Edit pokeapi_handler.py:**
```python
response = self.session.get(url, timeout=20)  # Increase timeout
```

### Error: "Permission denied" on logs

**Solution:**
```bash
chmod -R 755 battle_logs/
```

### Error: "Python not found"

**Solution:** Add Python to PATH or use full path:
```bash
C:\Python\python.exe main.py team-gen ...
```

## Running First Generation

When you run the system for the first time:

1. It will fetch Pokemon data from PokeAPI (2-5 minutes)
2. Cache data locally (no need to download again)
3. Generate your first team

**First run output:**
```
INFO:pokeapi_handler:Created cache directory: pokemon_data_cache
INFO:pokeapi_handler:Loading 151 Pokemon from kanto...
INFO:pokeapi_handler:Fetched Pokemon 1: bulbasaur
...
INFO:pokeapi_handler:Found 135 valid Pokemon for kanto
```

## Performance Tips

### Speed up team generation:

1. **Use cache:** Keep `pokemon_data_cache` directory
2. **Batch operations:** Generate multiple teams in sequence
3. **Pre-load regions:**
   ```python
   # In Python script
   engine = TeamEngine()
   engine.get_valid_pokemon_for_region('kanto')  # Pre-cache
   engine.get_valid_pokemon_for_region('johto')  # Pre-cache
   ```

### Reduce API calls:

1. Don't delete cache files
2. Use local copies of team data (JSON files)
3. Run analytics offline

## File Outputs

After running commands, check:

```
outputs/
├── gym_team_*.json           # Generated Gym Leader teams
├── challenger_team_*.json    # Generated Challenger teams
└── prediction_*.json         # Battle predictions

battle_logs/
├── predictions.json          # All predictions
├── results.json              # All battle results
├── analytics_report.json     # Latest analytics
└── battle_details/
    └── battle_*.json         # Individual battle logs
```

## Testing Your Setup

Run comprehensive test:

```bash
python -c "
from team_engine import TeamEngine
from challenger_engine import ChallengerSelectionEngine
from prediction_engine import BattlePredictionEngine

print('Testing Team Engine...')
team_gen = TeamEngine()
teams = team_gen.get_valid_pokemon_for_region('kanto')
print(f'✅ Found {len(teams)} valid Pokemon in Kanto')

print('Testing Engines...')
print('✅ All engines loaded successfully!')
"
```

## Next Steps

1. ✅ Read **README.md** for full documentation
2. ✅ Run `python main.py --help` for command options
3. ✅ Generate your first team: `python main.py team-gen --region kanto --type fire`
4. ✅ Try full pipeline as shown above
5. ✅ Record battle results and view analytics

## Support

If you encounter issues:

1. Check error message for hints
2. Review logs in `battle_logs/`
3. Verify internet connection (for PokeAPI)
4. Ensure all files have read/write permissions
5. Try on Python 3.9+ if using older version

## Version Info

- **System Version:** 1.0.0
- **Last Updated:** June 2026
- **Status:** Production Ready

---

**Ready to generate teams? Run:**
```bash
python main.py team-gen --region kanto --type fire --difficulty normal
```
