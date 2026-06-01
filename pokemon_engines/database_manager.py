"""
Database Manager - Creates and manages SQLite database for Pokemon Day system.
Implements Section XIII requirements: Pokemon data, team outputs, predictions, ground truth, audit logs.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path


class DatabaseManager:
    """Manages SQLite database for persistent logging and audit trails."""

    def __init__(self, db_file='pokemon_day.db'):
        self.db_file = db_file
        self.connection = None
        self.init_database()

    def init_database(self):
        """Initialize database connection and create tables."""
        self.connection = sqlite3.connect(self.db_file)
        self.connection.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        """Create all 6 required tables for Section XIII."""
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

    def log_pokemon_data(self, pokemon_id, name, region, generation, type1, type2,
                        hp, attack, defense, sp_atk, sp_def, speed, restricted):
        """Store Pokemon data in database."""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO pokemon_data
                (pokemon_id, pokemon_name, native_region, generation, type_1, type_2,
                 hp, attack, defense, special_attack, special_defense, speed, restricted_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (pokemon_id, name, region, generation, type1, type2, hp, attack,
                  defense, sp_atk, sp_def, speed, restricted))
            self.connection.commit()
            self.log_audit('INSERT', 'pokemon_data', pokemon_id,
                          'Pokemon added: {}'.format(name))
            return True
        except Exception as e:
            print("Error logging Pokemon: {}".format(e))
            return False

    def log_team_generated(self, region, ptype, difficulty, team, power_score):
        """Log when Team Engine generates a team."""
        try:
            cursor = self.connection.cursor()
            team_names = [p.get('name', 'Unknown') for p in team]

            cursor.execute('''
                INSERT INTO team_engine_output
                (section, gym_leader, region, type_specialization, difficulty,
                 generated_team, team_power_score, native_region_validation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', ('Gym Leader', 'Gym Leader', region, ptype, difficulty,
                  json.dumps(team_names), power_score, 'passed'))
            self.connection.commit()
            self.log_audit('INSERT', 'team_engine_output', None,
                          'Team generated: {}/{}/{}'.format(region, ptype, difficulty))
            return True
        except Exception as e:
            print("Error logging team: {}".format(e))
            return False

    def log_challenger_generated(self, region, strategy, gym_team, challenger_team, counter_score):
        """Log when Challenger Engine generates a counter-team."""
        try:
            cursor = self.connection.cursor()
            gym_names = [p.get('name', 'Unknown') for p in gym_team]
            challenger_names = [p.get('name', 'Unknown') for p in challenger_team]

            cursor.execute('''
                INSERT INTO challenger_engine_output
                (target_gym_leader, challenger_region, strategy, gym_leader_team,
                 recommended_challenger_team, counter_score)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', ('Gym Leader', region, strategy, json.dumps(gym_names),
                  json.dumps(challenger_names), counter_score))
            self.connection.commit()
            self.log_audit('INSERT', 'challenger_engine_output', None,
                          'Challenger selected: {}/{}'.format(region, strategy))
            return True
        except Exception as e:
            print("Error logging challenger: {}".format(e))
            return False

    def log_prediction(self, gym_team, challenger_team, predicted_winner, confidence,
                      prediction_reason=''):
        """Log a battle prediction BEFORE battle occurs."""
        try:
            cursor = self.connection.cursor()
            gym_names = [p.get('name', 'Unknown') for p in gym_team]
            challenger_names = [p.get('name', 'Unknown') for p in challenger_team]

            cursor.execute('''
                INSERT INTO predictions
                (gym_leader, challenger, gym_leader_team, challenger_team,
                 predicted_winner, confidence_score, prediction_reason)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', ('Gym Leader', 'Challenger', json.dumps(gym_names),
                  json.dumps(challenger_names), predicted_winner,
                  confidence, prediction_reason))
            self.connection.commit()

            match_id = cursor.lastrowid
            self.log_audit('INSERT', 'predictions', match_id,
                          'Prediction: {} to win ({}% confidence)'.format(
                              predicted_winner, int(confidence * 100)))
            return match_id
        except Exception as e:
            print("Error logging prediction: {}".format(e))
            return None

    def log_battle_result(self, match_id, actual_winner, replay_link,
                         final_score='', num_turns=0, screenshot_link='', notes=''):
        """Log actual battle result AFTER battle occurs."""
        try:
            # Get the prediction to check if correct
            cursor = self.connection.cursor()
            cursor.execute('SELECT predicted_winner FROM predictions WHERE match_id = ?',
                          (match_id,))
            pred_row = cursor.fetchone()

            if not pred_row:
                print("Prediction with match_id {} not found".format(match_id))
                return False

            predicted_winner = pred_row['predicted_winner']
            correct = 1 if (actual_winner == predicted_winner) else 0

            cursor.execute('''
                INSERT INTO ground_truth
                (match_id, actual_winner, correct_prediction, final_score,
                 number_of_turns, replay_link, screenshot_or_photo_link, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (match_id, actual_winner, correct, final_score, num_turns,
                  replay_link, screenshot_link, notes))
            self.connection.commit()

            self.log_audit('INSERT', 'ground_truth', match_id,
                          'Battle result: {} won (Prediction: {})'.format(
                              actual_winner, 'CORRECT' if correct else 'WRONG'))
            return True
        except Exception as e:
            print("Error logging battle result: {}".format(e))
            return False

    def log_audit(self, action, table, record_id, reason):
        """Create audit log entry for accountability."""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO audit_logs
                (user_or_operator, action_done, affected_table, affected_record_id, reason)
                VALUES (?, ?, ?, ?, ?)
            ''', ('System', action, table, record_id, reason))
            self.connection.commit()
        except Exception as e:
            print("Error logging audit: {}".format(e))

    def get_accuracy_metrics(self):
        """Calculate prediction accuracy metrics from ground truth."""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT
                    COUNT(*) as total,
                    SUM(correct_prediction) as correct,
                    ROUND(CAST(SUM(correct_prediction) AS FLOAT) / COUNT(*), 3) as accuracy
                FROM ground_truth WHERE match_id IS NOT NULL
            ''')
            row = cursor.fetchone()
            if row and row['total'] > 0:
                return {
                    'total_battles': row['total'],
                    'correct_predictions': row['correct'],
                    'accuracy': row['accuracy']
                }
            return {'total_battles': 0, 'correct_predictions': 0, 'accuracy': 0.0}
        except Exception as e:
            print("Error calculating metrics: {}".format(e))
            return {}

    def get_confusion_matrix(self):
        """Get confusion matrix from ground truth data."""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT
                    SUM(CASE WHEN correct_prediction = 1 THEN 1 ELSE 0 END) as tp_tn,
                    SUM(CASE WHEN correct_prediction = 0 THEN 1 ELSE 0 END) as fp_fn
                FROM ground_truth
            ''')
            row = cursor.fetchone()
            if row:
                return {
                    'true_positives': row['tp_tn'] or 0,
                    'false_positives': row['fp_fn'] or 0,
                    'total': (row['tp_tn'] or 0) + (row['fp_fn'] or 0)
                }
            return {}
        except Exception as e:
            print("Error getting confusion matrix: {}".format(e))
            return {}

    def export_to_csv(self, table_name, filename):
        """Export any table to CSV for reporting."""
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM {} ORDER BY timestamp DESC'.format(table_name))
            rows = cursor.fetchall()

            if not rows:
                print("No data in {}".format(table_name))
                return False

            # Get column names
            columns = [description[0] for description in cursor.description]

            with open(filename, 'w') as f:
                # Write header
                f.write(','.join(columns) + '\n')

                # Write data
                for row in rows:
                    values = []
                    for v in row:
                        if isinstance(v, str) and (',' in v or '"' in v):
                            values.append('"{}"'.format(v.replace('"', '""')))
                        else:
                            values.append(str(v) if v is not None else '')
                    f.write(','.join(values) + '\n')

            print("Exported {} records from {} to {}".format(len(rows), table_name, filename))
            return True
        except Exception as e:
            print("Error exporting to CSV: {}".format(e))
            return False

    def get_all_tables_summary(self):
        """Get summary of all tables."""
        try:
            cursor = self.connection.cursor()
            tables = ['pokemon_data', 'team_engine_output', 'challenger_engine_output',
                     'predictions', 'ground_truth', 'audit_logs']

            summary = {}
            for table in tables:
                cursor.execute('SELECT COUNT(*) as count FROM {}'.format(table))
                count = cursor.fetchone()['count']
                summary[table] = count

            return summary
        except Exception as e:
            print("Error getting summary: {}".format(e))
            return {}

    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()


if __name__ == "__main__":
    # Test database creation
    db = DatabaseManager()
    print("Database initialized successfully!")
    print("Tables created: {}".format(db.get_all_tables_summary()))
    db.close()
