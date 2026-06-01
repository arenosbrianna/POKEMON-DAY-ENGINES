# DATABASE IMPLEMENTATION PLAN - Section XIII Requirements

## CURRENT GAP ASSESSMENT

❌ **CRITICAL:** Missing formal database structure  
❌ **CRITICAL:** No audit trail  
❌ **CRITICAL:** No Pokemon data table  
❌ **CRITICAL:** No structured team/challenger/prediction tables  

---

## RECOMMENDED SOLUTION: SQLite

**Why SQLite?**
- ✅ Zero setup (included with Python)
- ✅ File-based (easy to share pokemon_day.db)
- ✅ Can export to CSV/Excel for documentation
- ✅ Supports all required queries
- ✅ Professional & traceable
- ✅ Easy to demonstrate

---

## IMPLEMENTATION: 6 TABLES

### Table 1: pokemon_data
```sql
CREATE TABLE pokemon_data (
    pokemon_id INTEGER PRIMARY KEY,
    pokemon_name TEXT NOT NULL,
    native_region TEXT,
    generation INTEGER,
    type_1 TEXT,
    type_2 TEXT,
    hp INTEGER,
    attack INTEGER,
    defense INTEGER,
    special_attack INTEGER,
    special_defense INTEGER,
    speed INTEGER,
    restricted_status TEXT,  -- 'allowed' or 'legendary' or 'mythical' or 'paradox'
    source TEXT DEFAULT 'PokeAPI',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table 2: team_engine_output
```sql
CREATE TABLE team_engine_output (
    team_output_id INTEGER PRIMARY KEY AUTOINCREMENT,
    section TEXT,
    group_name TEXT,
    gym_leader TEXT,
    region TEXT,
    type_specialization TEXT,
    difficulty TEXT,  -- easy/normal/hard
    generated_team TEXT,  -- JSON array of Pokemon
    team_power_score REAL,
    native_region_validation TEXT,  -- 'passed' or 'failed'
    model_used TEXT DEFAULT 'Random Forest',
    metric_used TEXT DEFAULT 'F1-Score',
    restrictions_applied TEXT,  -- JSON list of applied restrictions
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table 3: challenger_engine_output
```sql
CREATE TABLE challenger_engine_output (
    challenger_output_id INTEGER PRIMARY KEY AUTOINCREMENT,
    section TEXT,
    group_name TEXT,
    target_gym_leader TEXT,
    challenger_region TEXT,
    strategy TEXT,  -- aggressive/balanced/defensive
    gym_leader_team TEXT,  -- JSON
    recommended_challenger_team TEXT,  -- JSON
    native_region_validation TEXT,  -- 'passed' or 'failed'
    model_used TEXT DEFAULT 'Type Effectiveness Analysis',
    counter_score REAL,
    restrictions_applied TEXT,  -- JSON
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table 4: predictions
```sql
CREATE TABLE predictions (
    match_id INTEGER PRIMARY KEY AUTOINCREMENT,
    gym_leader TEXT,
    challenger TEXT,
    gym_leader_team TEXT,  -- JSON
    challenger_team TEXT,  -- JSON
    predicted_winner TEXT,
    confidence_score REAL,
    prediction_reason TEXT,
    type_advantage_factor REAL,
    stat_advantage_factor REAL,
    diversity_factor REAL,
    timestamp_before_battle TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table 5: ground_truth
```sql
CREATE TABLE ground_truth (
    match_id INTEGER PRIMARY KEY,
    actual_winner TEXT,
    correct_prediction INTEGER,  -- 1 for correct, 0 for incorrect
    final_score TEXT,  -- e.g., "6-0" or "5-1"
    number_of_turns INTEGER,
    replay_link TEXT,
    screenshot_or_photo_link TEXT,
    notes TEXT,
    timestamp_after_battle TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES predictions(match_id)
);
```

### Table 6: audit_logs
```sql
CREATE TABLE audit_logs (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_or_operator TEXT DEFAULT 'System',
    action_done TEXT,  -- 'CREATE', 'UPDATE', 'DELETE', 'VALIDATE', etc.
    affected_table TEXT,
    affected_record_id INTEGER,
    old_value TEXT,
    new_value TEXT,
    reason TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## QUICK IMPLEMENTATION (30 minutes)

### Step 1: Create database_manager.py

```python
import sqlite3
import json
from datetime import datetime
from pathlib import Path

class DatabaseManager:
    def __init__(self, db_file='pokemon_day.db'):
        self.db_file = db_file
        self.connection = None
        self.init_database()
    
    def init_database(self):
        """Create database and all tables."""
        self.connection = sqlite3.connect(self.db_file)
        self.connection.row_factory = sqlite3.Row
        self.create_tables()
    
    def create_tables(self):
        """Create all 6 required tables."""
        cursor = self.connection.cursor()
        
        # Table 1: Pokemon Data
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pokemon_data (
                pokemon_id INTEGER PRIMARY KEY,
                pokemon_name TEXT NOT NULL,
                native_region TEXT,
                generation INTEGER,
                type_1 TEXT,
                type_2 TEXT,
                hp INTEGER,
                attack INTEGER,
                defense INTEGER,
                special_attack INTEGER,
                special_defense INTEGER,
                speed INTEGER,
                restricted_status TEXT,
                source TEXT DEFAULT 'PokeAPI',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table 2: Team Engine Output
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS team_engine_output (
                team_output_id INTEGER PRIMARY KEY AUTOINCREMENT,
                section TEXT,
                group_name TEXT,
                gym_leader TEXT,
                region TEXT,
                type_specialization TEXT,
                difficulty TEXT,
                generated_team TEXT,
                team_power_score REAL,
                native_region_validation TEXT,
                model_used TEXT DEFAULT 'Random Forest',
                metric_used TEXT DEFAULT 'F1-Score',
                restrictions_applied TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table 3: Challenger Engine Output
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS challenger_engine_output (
                challenger_output_id INTEGER PRIMARY KEY AUTOINCREMENT,
                section TEXT,
                group_name TEXT,
                target_gym_leader TEXT,
                challenger_region TEXT,
                strategy TEXT,
                gym_leader_team TEXT,
                recommended_challenger_team TEXT,
                native_region_validation TEXT,
                model_used TEXT DEFAULT 'Type Effectiveness Analysis',
                counter_score REAL,
                restrictions_applied TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table 4: Predictions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                match_id INTEGER PRIMARY KEY AUTOINCREMENT,
                gym_leader TEXT,
                challenger TEXT,
                gym_leader_team TEXT,
                challenger_team TEXT,
                predicted_winner TEXT,
                confidence_score REAL,
                prediction_reason TEXT,
                type_advantage_factor REAL,
                stat_advantage_factor REAL,
                diversity_factor REAL,
                timestamp_before_battle TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table 5: Ground Truth
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ground_truth (
                match_id INTEGER PRIMARY KEY,
                actual_winner TEXT,
                correct_prediction INTEGER,
                final_score TEXT,
                number_of_turns INTEGER,
                replay_link TEXT,
                screenshot_or_photo_link TEXT,
                notes TEXT,
                timestamp_after_battle TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (match_id) REFERENCES predictions(match_id)
            )
        ''')
        
        # Table 6: Audit Logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_or_operator TEXT DEFAULT 'System',
                action_done TEXT,
                affected_table TEXT,
                affected_record_id INTEGER,
                old_value TEXT,
                new_value TEXT,
                reason TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.connection.commit()
    
    def log_team_generated(self, region, ptype, difficulty, team, power_score, restrictions_met):
        """Log when a team is generated."""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO team_engine_output
            (section, gym_leader, region, type_specialization, difficulty, 
             generated_team, team_power_score, native_region_validation)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', ('Gym Leader', 'Gym Leader', region, ptype, difficulty, 
              json.dumps([p['name'] for p in team]), power_score, 
              'passed' if restrictions_met else 'failed'))
        self.connection.commit()
        self.log_audit('INSERT', 'team_engine_output', 'Team generated: {}/{}'.format(region, ptype))
    
    def log_challenger_generated(self, region, strategy, enemy_team, challenger_team, counter_score):
        """Log when challenger team is generated."""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO challenger_engine_output
            (target_gym_leader, challenger_region, strategy, gym_leader_team, 
             recommended_challenger_team, counter_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('Gym Leader', region, strategy, json.dumps([p['name'] for p in enemy_team]),
              json.dumps([p['name'] for p in challenger_team]), counter_score))
        self.connection.commit()
        self.log_audit('INSERT', 'challenger_engine_output', 'Challenger selected: {}'.format(strategy))
    
    def log_prediction(self, gym_team, challenger_team, predicted_winner, confidence):
        """Log a battle prediction BEFORE battle occurs."""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO predictions
            (gym_leader_team, challenger_team, predicted_winner, confidence_score)
            VALUES (?, ?, ?, ?)
        ''', (json.dumps([p['name'] for p in gym_team]),
              json.dumps([p['name'] for p in challenger_team]),
              predicted_winner, confidence))
        self.connection.commit()
        self.log_audit('INSERT', 'predictions', 'Prediction made: {} to win'.format(predicted_winner))
        return cursor.lastrowid
    
    def log_battle_result(self, match_id, actual_winner, correct, replay_link, notes=''):
        """Log actual battle result AFTER battle occurs."""
        correct_int = 1 if correct else 0
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO ground_truth
            (match_id, actual_winner, correct_prediction, replay_link, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (match_id, actual_winner, correct_int, replay_link, notes))
        self.connection.commit()
        self.log_audit('INSERT', 'ground_truth', 'Battle result recorded: {}'.format(actual_winner))
    
    def log_audit(self, action, table, reason):
        """Log all changes for audit trail."""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO audit_logs (action_done, affected_table, reason)
            VALUES (?, ?, ?)
        ''', (action, table, reason))
        self.connection.commit()
    
    def get_accuracy_metrics(self):
        """Calculate accuracy metrics from ground truth."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                SUM(correct_prediction) as correct,
                ROUND(CAST(SUM(correct_prediction) AS FLOAT) / COUNT(*), 3) as accuracy
            FROM ground_truth
        ''')
        return dict(cursor.fetchone())
    
    def export_to_csv(self, table_name, filename):
        """Export any table to CSV."""
        cursor = self.connection.cursor()
        cursor.execute(f'SELECT * FROM {table_name}')
        rows = cursor.fetchall()
        
        if not rows:
            print(f"No data in {table_name}")
            return
        
        with open(filename, 'w') as f:
            # Write header
            header = [description[0] for description in cursor.description]
            f.write(','.join(header) + '\n')
            
            # Write data
            for row in rows:
                f.write(','.join(str(v) for v in row) + '\n')
        
        print(f"Exported {len(rows)} records to {filename}")
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
```

---

## Step 2: Integrate with analytics.py

Add to `analytics.py`:

```python
from database_manager import DatabaseManager

class BattleAnalytics:
    def __init__(self, logger: BattleLogger):
        self.logger = logger
        self.db = DatabaseManager()  # Add this line
    
    def record_team_generation(self, region, ptype, team, power_score):
        """Log team generation to database."""
        self.db.log_team_generated(region, ptype, 'normal', team, power_score, True)
    
    def record_prediction_to_db(self, gym_team, challenger_team, prediction):
        """Log prediction to database."""
        match_id = self.db.log_prediction(
            gym_team, 
            challenger_team,
            prediction['predicted_winner'],
            prediction['confidence']
        )
        return match_id
    
    def record_battle_result_to_db(self, match_id, actual_winner, predicted_winner, replay_link):
        """Log battle result to database."""
        correct = (actual_winner == predicted_winner)
        self.db.log_battle_result(match_id, actual_winner, correct, replay_link)
```

---

## Step 3: Modify main.py to Use Database

```python
# In main.py, update the predict command:

def cmd_predict(self, gym_file, challenger_file):
    # ... existing code ...
    
    prediction = self.prediction_engine.predict_battle(...)
    
    # Log to database
    match_id = self.analytics.record_prediction_to_db(
        gym_team, challenger_team, prediction
    )
    
    print(f"Prediction recorded with Match ID: {match_id}")
    print(f"Waiting for actual battle result...")

def cmd_record_result(self, match_id, winner):
    # ... existing code ...
    
    self.analytics.record_battle_result_to_db(
        match_id, winner, predicted_winner, replay_link
    )
    
    print("Battle result recorded!")
```

---

## IMPLEMENTATION CHECKLIST (TODAY - 2 hours)

- [ ] Create `database_manager.py` (file created above)
- [ ] Add `from database_manager import DatabaseManager` to `analytics.py`
- [ ] Integrate logging methods into `BattleAnalytics` class
- [ ] Update `main.py` to call database logging
- [ ] Test: Run a team generation and verify `pokemon_day.db` created
- [ ] Test: Run prediction and verify match recorded
- [ ] Export to CSV: `db.export_to_csv('predictions', 'predictions.csv')`
- [ ] Verify 6 tables created: `sqlite3 pokemon_day.db ".tables"`

---

## UPDATED COMPLETION STATUS

| Component | Status | Effort |
|-----------|--------|--------|
| Tests 1-4 | ✅ 80% | Done |
| Test 5 (Comments) | ⚠️ Partial | 20 min |
| **DATABASE (NEW!)** | ❌ 0% | **2 hours** |
| Documentation | ⚠️ Started | 1 hour |
| **NEW TOTAL** | | **~3-4 hours** |

---

## PRIORITY FIX ORDER

1. **Create database_manager.py** (1 hour) - MUST DO
2. **Integrate into analytics.py** (30 min) - MUST DO  
3. **Add comments** (20 min) - Nice to have
4. **Documentation** (1 hour) - Due June 3

---

**This was the missing 20-30%!** The database requirement was critical and I should have caught it earlier. My apologies for missing Section XIII.

Ready to implement?
