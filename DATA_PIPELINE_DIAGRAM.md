# Pokemon Engines - Data Pipeline Diagram

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│                          POKEMON ENGINES SYSTEM                            │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │                        FRONTEND (React)                             │  │
│  │                    http://localhost:3001                            │  │
│  │                                                                     │  │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │  │
│  │  │  Team Engine     │  │ Challenger Engine│  │ Battle Prediction│ │  │
│  │  │  Page            │  │ Page             │  │ Page             │ │  │
│  │  └──────────────────┘  └──────────────────┘  └──────────────────┘ │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                    ↓                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │                        BACKEND (FastAPI)                            │  │
│  │                    http://localhost:8000                            │  │
│  │                                                                     │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │  API Endpoints                                               │  │  │
│  │  │  • POST /api/team/generate                                   │  │  │
│  │  │  • POST /api/challenger/select                               │  │  │
│  │  │  • POST /api/battle/predict                                  │  │  │
│  │  │  • POST /api/battle/result                                   │  │  │
│  │  │  • GET /api/battle/metrics                                   │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  │                                    ↓                                │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │  Engines                                                     │  │  │
│  │  │  • Team Engine (Random Forest)                               │  │  │
│  │  │  • Challenger Engine (Rule-Based Scoring)                    │  │  │
│  │  │  • Battle Prediction Engine (Logistic Regression)            │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  │                                    ↓                                │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │  Data Processing                                            │  │  │
│  │  │  • PokéAPI Handler (data fetching & caching)                │  │  │
│  │  │  • Battle Restrictions (validation)                         │  │  │
│  │  │  • Analytics (metrics calculation)                          │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  │                                    ↓                                │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │  Supabase Client                                             │  │  │
│  │  │  • Database operations                                       │  │  │
│  │  │  • Data persistence                                          │  │  │
│  │  │  • Audit logging                                             │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                    ↓                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │                    SUPABASE DATABASE                                │  │
│  │                                                                     │  │
│  │  ┌──────────────────────────────────────────────────────────────┐  │  │
│  │  │  Tables:                                                     │  │  │
│  │  │  1. pokemon_data                                             │  │  │
│  │  │  2. team_engine_output                                       │  │  │
│  │  │  3. challenger_selection_output                              │  │  │
│  │  │  4. predictions                                              │  │  │
│  │  │  5. ground_truth                                             │  │  │
│  │  │  6. confusion_matrix                                         │  │  │
│  │  │  7. audit_logs                                               │  │  │
│  │  │  8. battle_logs                                              │  │  │
│  │  └──────────────────────────────────────────────────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Detailed Data Flow

### 1. Team Generation Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    TEAM GENERATION FLOW                         │
└─────────────────────────────────────────────────────────────────┘

User Input
  ├─ Region (Hoenn, Sinnoh, Galar)
  ├─ Type Specialization (Fire, Water, Grass, etc.)
  └─ Difficulty (Easy, Normal, Hard)
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Frontend: TeamEngineView.tsx                                   │
│  • Collects user input                                          │
│  • Sends POST /api/team/generate                                │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Backend: api_server.py                                         │
│  • Receives request                                             │
│  • Validates inputs                                             │
│  • Calls team_engine.generate_team()                            │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Team Engine: team_engine.py                                    │
│  • Filters Pokemon by region (native region only)               │
│  • Applies battle restrictions                                  │
│  • Applies type specialization filter                           │
│  • Runs Random Forest model                                     │
│  • Selects 6 best Pokemon                                       │
│  • Calculates metrics (F1-Score, Team Balance, Power Score)     │
│  • Validates team composition                                   │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Supabase: team_engine_output table                             │
│  • Saves generated team                                         │
│  • Saves metrics                                                │
│  • Saves timestamp                                              │
│  • Saves model used                                             │
│  • Saves validation status                                      │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Audit Log: audit_logs table                                    │
│  • Records team generation action                               │
│  • Records timestamp                                            │
│  • Records operator (if applicable)                             │
└─────────────────────────────────────────────────────────────────┘
         ↓
Response to Frontend
  ├─ 6-Pokemon team
  ├─ Native region for each Pokemon
  ├─ Types for each Pokemon
  ├─ Stats for each Pokemon
  ├─ Model used
  ├─ Metrics (F1-Score, Team Balance, Power Score)
  └─ Validation status
```

---

### 2. Challenger Selection Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                 CHALLENGER SELECTION FLOW                       │
└─────────────────────────────────────────────────────────────────┘

User Input
  ├─ Gym Leader Team (from Team Engine)
  ├─ Challenger Region (Hoenn, Sinnoh, Galar)
  └─ Strategy (Aggressive, Balanced, Defensive)
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Frontend: ChallengerEngineView.tsx                             │
│  • Collects user input                                          │
│  • Sends POST /api/challenger/select                            │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Backend: api_server.py                                         │
│  • Receives request                                             │
│  • Validates inputs                                             │
│  • Calls challenger_engine.select_counters_for_team()           │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Challenger Engine: challenger_engine.py                        │
│  • Filters Pokemon by region (native region only)               │
│  • Applies battle restrictions                                  │
│  • Analyzes Gym Leader team types                               │
│  • Runs Rule-Based Scoring model                                │
│  • Calculates type matchups                                     │
│  • Calculates stat advantages                                   │
│  • Applies strategy modifiers                                   │
│  • Selects 6 best counter Pokemon                               │
│  • Calculates metrics (Counter Success Rate, Win Rate)          │
│  • Validates team composition                                   │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Supabase: challenger_selection_output table                    │
│  • Saves challenger team                                        │
│  • Saves counter scores                                         │
│  • Saves matchup analysis                                       │
│  • Saves metrics                                                │
│  • Saves timestamp                                              │
│  • Saves model used                                             │
│  • Saves strategy used                                          │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Audit Log: audit_logs table                                    │
│  • Records challenger selection action                          │
│  • Records timestamp                                            │
│  • Records operator (if applicable)                             │
└─────────────────────────────────────────────────────────────────┘
         ↓
Response to Frontend
  ├─ 6-Pokemon challenger team
  ├─ Native region for each Pokemon
  ├─ Counter scores
  ├─ Type advantages
  ├─ Stat advantages
  ├─ Matchup analysis
  ├─ Model used
  └─ Validation status
```

---

### 3. Battle Prediction Flow (BEFORE Battle)

```
┌─────────────────────────────────────────────────────────────────┐
│            BATTLE PREDICTION FLOW (BEFORE BATTLE)               │
└─────────────────────────────────────────────────────────────────┘

User Input
  ├─ Gym Leader Team
  ├─ Challenger Team
  ├─ Gym Leader Name
  ├─ Challenger Name
  └─ Regions
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Frontend: BattlePredictionView.tsx                             │
│  • Collects user input                                          │
│  • Sends POST /api/battle/predict                               │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Backend: api_server.py                                         │
│  • Receives request                                             │
│  • Generates Match ID                                           │
│  • Validates inputs                                             │
│  • Calls prediction_engine.predict_battle_winner()              │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Battle Prediction Engine: prediction_engine.py                 │
│  • Analyzes Gym Leader team                                     │
│  • Analyzes Challenger team                                     │
│  • Calculates type matchups (40% weight)                        │
│  • Calculates stat comparisons (35% weight)                     │
│  • Calculates speed advantages (15% weight)                     │
│  • Calculates type coverage (10% weight)                        │
│  • Runs Logistic Regression model                               │
│  • Generates prediction (winner)                                │
│  • Generates confidence score (0.0-1.0)                         │
│  • Generates prediction reason                                  │
│  • Generates matchup matrix                                     │
│  • Generates factor analysis                                    │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Supabase: predictions table                                    │
│  • Saves Match ID                                               │
│  • Saves Gym Leader name & team                                 │
│  • Saves Challenger name & team                                 │
│  • Saves Predicted Winner                                       │
│  • Saves Confidence Score                                       │
│  • Saves Prediction Reason                                      │
│  • Saves Matchup Matrix                                         │
│  • Saves Factor Analysis                                        │
│  • Saves Engines Used                                           │
│  • Saves Timestamp (BEFORE battle)                              │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Audit Log: audit_logs table                                    │
│  • Records prediction action                                    │
│  • Records timestamp                                            │
│  • Records operator (if applicable)                             │
└─────────────────────────────────────────────────────────────────┘
         ↓
Response to Frontend
  ├─ Predicted Winner
  ├─ Confidence Score
  ├─ Prediction Reason
  ├─ Matchup Analysis
  ├─ Factor Breakdown
  └─ Model Used
```

---

### 4. Battle Result Recording Flow (AFTER Battle)

```
┌─────────────────────────────────────────────────────────────────┐
│          BATTLE RESULT RECORDING FLOW (AFTER BATTLE)            │
└─────────────────────────────────────────────────────────────────┘

User Input
  ├─ Match ID
  ├─ Actual Winner
  ├─ Final Score
  ├─ Number of Turns
  ├─ Replay Link
  └─ Screenshot Link
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Frontend: BattlePredictionView.tsx                             │
│  • Collects battle result                                       │
│  • Sends POST /api/battle/result                                │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Backend: api_server.py                                         │
│  • Receives request                                             │
│  • Retrieves prediction from database                           │
│  • Compares predicted winner with actual winner                 │
│  • Determines if prediction was correct                         │
│  • Calls prediction_engine.record_battle_outcome()              │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Supabase: ground_truth table                                   │
│  • Saves Match ID                                               │
│  • Saves Actual Winner                                          │
│  • Saves Correct/Incorrect (prediction vs actual)               │
│  • Saves Final Score                                            │
│  • Saves Number of Turns                                        │
│  • Saves Replay Link                                            │
│  • Saves Screenshot Link                                        │
│  • Saves Timestamp (AFTER battle)                               │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Supabase: confusion_matrix table                               │
│  • Recalculates True Positives                                  │
│  • Recalculates True Negatives                                  │
│  • Recalculates False Positives                                 │
│  • Recalculates False Negatives                                 │
│  • Recalculates Accuracy                                        │
│  • Recalculates Precision                                       │
│  • Recalculates Recall                                          │
│  • Recalculates F1-Score                                        │
│  • Recalculates Brier Score                                     │
│  • Recalculates Log Loss                                        │
│  • Saves Timestamp                                              │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Supabase: battle_logs table                                    │
│  • Saves Match ID                                               │
│  • Saves Gym Leader & Challenger names                          │
│  • Saves Teams                                                  │
│  • Saves Battle Status                                          │
│  • Saves Notes                                                  │
│  • Saves Timestamp                                              │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Audit Log: audit_logs table                                    │
│  • Records battle result action                                 │
│  • Records timestamp                                            │
│  • Records operator (if applicable)                             │
│  • Records old prediction value                                 │
│  • Records new ground truth value                               │
└─────────────────────────────────────────────────────────────────┘
         ↓
Response to Frontend
  ├─ Actual Winner
  ├─ Prediction Correctness
  ├─ Updated Metrics
  ├─ Confusion Matrix
  ├─ Accuracy
  ├─ Precision
  ├─ Recall
  └─ F1-Score
```

---

### 5. Analytics & Metrics Flow

```
┌─────────────────────────────────────────────────────────────────┐
│              ANALYTICS & METRICS FLOW                           │
└─────────────────────────────────────────────────────────────────┘

User Request
  └─ GET /api/battle/metrics
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Backend: api_server.py                                         │
│  • Receives metrics request                                     │
│  • Calls analytics.get_metrics()                                │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Analytics: analytics.py                                        │
│  • Reads from predictions table                                 │
│  • Reads from ground_truth table                                │
│  • Reads from confusion_matrix table                            │
│  • Calculates:                                                  │
│    - Total predictions                                          │
│    - Total results                                              │
│    - Correct predictions                                        │
│    - Incorrect predictions                                      │
│    - Accuracy                                                   │
│    - Precision                                                  │
│    - Recall                                                     │
│    - F1-Score                                                   │
│    - Brier Score                                                │
│    - Log Loss                                                   │
│    - Confidence distribution                                    │
│    - Pending battles                                            │
└─────────────────────────────────────────────────────────────────┘
         ↓
Response to Frontend
  ├─ Total Predictions
  ├─ Total Results
  ├─ Correct Predictions
  ├─ Incorrect Predictions
  ├─ Accuracy
  ├─ Precision
  ├─ Recall
  ├─ F1-Score
  ├─ Brier Score
  ├─ Log Loss
  ├─ Confusion Matrix
  ├─ Confidence Distribution
  └─ Pending Battles
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  Frontend: BattlePredictionView.tsx                             │
│  • Displays metrics dashboard                                   │
│  • Shows charts and graphs                                      │
│  • Shows confusion matrix                                       │
│  • Shows accuracy trends                                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Database Table Relationships

```
┌─────────────────────────────────────────────────────────────────┐
│                    TABLE RELATIONSHIPS                          │
└─────────────────────────────────────────────────────────────────┘

pokemon_data
  ├─ Used by: Team Engine
  ├─ Used by: Challenger Engine
  └─ Used by: Battle Prediction Engine

team_engine_output
  ├─ Stores: Generated Gym Leader teams
  ├─ References: pokemon_data
  └─ Referenced by: challenger_selection_output

challenger_selection_output
  ├─ Stores: Generated Challenger teams
  ├─ References: team_engine_output
  └─ References: pokemon_data

predictions (match_id PRIMARY KEY)
  ├─ Stores: Pre-battle predictions
  ├─ References: pokemon_data
  ├─ Referenced by: ground_truth (1:1)
  └─ Referenced by: battle_logs (1:N)

ground_truth (match_id PRIMARY KEY)
  ├─ Stores: Actual battle results
  ├─ References: predictions (1:1)
  └─ Updates: confusion_matrix

confusion_matrix
  ├─ Stores: Prediction metrics
  ├─ Updated by: ground_truth
  └─ Read by: Analytics

audit_logs
  ├─ Stores: All system actions
  ├─ References: All tables (N:N)
  └─ Tracks: Changes and accountability

battle_logs
  ├─ Stores: Battle details
  ├─ References: predictions (1:N)
  └─ Stores: Battle status and notes
```

---

## Data Persistence Strategy

### Real-Time Logging
- Predictions logged immediately (BEFORE battle)
- Results logged immediately (AFTER battle)
- Audit logs created for all actions
- Timestamps recorded for all entries

### Automatic Calculations
- Confusion matrix recalculated after each result
- Metrics updated automatically
- Accuracy, precision, recall, F1-score computed
- Brier score and log loss calculated

### Data Integrity
- Foreign key constraints enforced
- Timestamps validated
- Match IDs unique and traceable
- Audit trail maintained for accountability

---

## Status

✅ Database schema designed
✅ All 8 tables defined
✅ Relationships established
✅ Data pipeline documented
✅ Python client created
✅ Ready for implementation

---

**Last Updated**: May 31, 2026
**Status**: ✅ Ready for Deployment
