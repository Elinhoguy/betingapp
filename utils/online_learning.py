"""
Online Learning Module for Continuous Model Improvement
Supports incremental updates and batch retraining
"""

import pandas as pd
import numpy as np
import joblib
import os
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.model import SportsPredictionModel


class OnlineLearner:
    """
    Manages continuous learning from new match data
    Supports both incremental updates and periodic retraining
    """
    
    def __init__(self, model_path='models/prediction_model.joblib', 
                 data_path='data/historical_matches.csv'):
        self.model_path = model_path
        self.data_path = data_path
        self.model = None
        self.new_data_buffer = []
        self.retrain_threshold = 100  # Retrain after X new matches
        
    def load_model(self):
        """Load existing model"""
        if os.path.exists(self.model_path):
            self.model = SportsPredictionModel(use_tensorflow=False)
            self.model.load(self.model_path)
            print(f"Model loaded from {self.model_path}")
            return True
        return False
    
    def add_new_match(self, match_data):
        """
        Add a new match result to the buffer
        
        match_data: dict with match information
        """
        self.new_data_buffer.append(match_data)
        
        # Check if retraining is needed
        if len(self.new_data_buffer) >= self.retrain_threshold:
            print(f"Buffer reached {len(self.new_data_buffer)} matches. Consider retraining.")
            return True
        
        return False
    
    def add_new_matches_batch(self, matches_df):
        """Add multiple matches at once"""
        for _, row in matches_df.iterrows():
            self.new_data_buffer.append(row.to_dict())
        
        print(f"Added {len(matches_df)} matches to buffer. Total buffer: {len(self.new_data_buffer)}")
        
        if len(self.new_data_buffer) >= self.retrain_threshold:
            return True
        return False
    
    def retrain_model(self, force=False):
        """
        Retrain model with all available data including new matches
        
        Args:
            force: If True, retrain even if buffer is small
        """
        
        if not force and len(self.new_data_buffer) < self.retrain_threshold:
            print(f"Buffer too small ({len(self.new_data_buffer)}). Need {self.retrain_threshold} for retraining.")
            return False
        
        if len(self.new_data_buffer) == 0:
            print("No new data to train on")
            return False
        
        # Load existing data
        if os.path.exists(self.data_path):
            existing_data = pd.read_csv(self.data_path)
        else:
            existing_data = pd.DataFrame()
        
        # Create new data DataFrame
        new_data = pd.DataFrame(self.new_data_buffer)
        
        # Combine datasets
        if len(existing_data) > 0:
            combined_data = pd.concat([existing_data, new_data], ignore_index=True)
        else:
            combined_data = new_data
        
        print(f"Training on {len(combined_data)} total matches")
        
        # Remove duplicates based on match_id
        combined_data = combined_data.drop_duplicates(subset=['match_id'], keep='last')
        
        # Initialize or reload model
        self.model = SportsPredictionModel(use_tensorflow=False)
        
        # Train model
        metrics = self.model.fit(combined_data, epochs=30, batch_size=32)
        
        # Save updated model
        self.model.save(self.model_path)
        
        # Update historical data file
        combined_data.to_csv(self.data_path, index=False)
        
        # Clear buffer
        self.new_data_buffer = []
        
        print("Model retrained successfully!")
        
        return metrics
    
    def incremental_update(self, match_data):
        """
        Perform incremental update (partial fit) - limited support
        
        Note: sklearn's MLPClassifier doesn't support true incremental learning,
        but we can do partial retrains on recent data
        """
        
        # For now, just add to buffer
        # True incremental learning would require a different architecture
        return self.add_new_match(match_data)
    
    def get_buffer_stats(self):
        """Get statistics about buffered matches"""
        if len(self.new_data_buffer) == 0:
            return {"count": 0}
        
        df = pd.DataFrame(self.new_data_buffer)
        
        stats = {
            "count": len(df),
            "home_wins": len(df[df['result'] == 0]) if 'result' in df.columns else 0,
            "draws": len(df[df['result'] == 1]) if 'result' in df.columns else 0,
            "away_wins": len(df[df['result'] == 2]) if 'result' in df.columns else 0,
            "avg_goals": (df['home_goals'] + df['away_goals']).mean() if 'home_goals' in df.columns else 0
        }
        
        return stats
    
    def clear_buffer(self):
        """Clear the new data buffer"""
        self.new_data_buffer = []
        print("Buffer cleared")


def simulate_online_learning(n_new_matches=50):
    """
    Simulate online learning scenario with new matches
    """
    
    print("="*60)
    print("ONLINE LEARNING SIMULATION")
    print("="*60)
    
    # Initialize learner
    learner = OnlineLearner()
    
    # Load existing model
    if not learner.load_model():
        print("No existing model found. Training initial model first.")
        return
    
    # Generate some synthetic new matches
    print(f"\nSimulating {n_new_matches} new matches...")
    
    np.random.seed(123)
    new_matches = []
    
    teams = [f"Team_{i}" for i in range(1, 41)]
    
    for i in range(n_new_matches):
        home_team = np.random.choice(teams)
        away_team = np.random.choice([t for t in teams if t != home_team])
        
        home_xg = np.random.uniform(0.8, 2.5)
        away_xg = np.random.uniform(0.5, 2.0)
        
        home_goals = np.random.poisson(home_xg)
        away_goals = np.random.poisson(away_xg)
        
        if home_goals > away_goals:
            result = 0
        elif home_goals == away_goals:
            result = 1
        else:
            result = 2
        
        match = {
            'match_id': 5000 + i + 1,
            'date': (datetime.now()).strftime('%Y-%m-%d'),
            'home_team': home_team,
            'away_team': away_team,
            'home_goals': home_goals,
            'away_goals': away_goals,
            'result': result,
            'home_xg': round(home_xg, 2),
            'away_xg': round(away_xg, 2),
            'home_shots': int(np.random.poisson(home_xg * 3)),
            'away_shots': int(np.random.poisson(away_xg * 3)),
            'home_shots_on_target': int(np.random.poisson(home_xg * 1.5)),
            'away_shots_on_target': int(np.random.poisson(away_xg * 1.5)),
            'home_possession': round(np.random.uniform(0.35, 0.65), 2),
            'away_possession': round(1 - np.random.uniform(0.35, 0.65), 2),
            'form_home_last5': round(np.random.uniform(0.2, 0.9), 2),
            'form_away_last5': round(np.random.uniform(0.2, 0.9), 2),
            'home_goal_diff_avg': round(np.random.uniform(-1, 1), 2),
            'away_goal_diff_avg': round(np.random.uniform(-1, 1), 2),
            'home_attacking_strength': round(np.random.uniform(0.8, 1.5), 2),
            'away_attacking_strength': round(np.random.uniform(0.8, 1.5), 2),
            'home_defensive_strength': round(np.random.uniform(0.8, 1.5), 2),
            'away_defensive_strength': round(np.random.uniform(0.8, 1.5), 2),
            'odds_home': round(np.random.uniform(1.5, 4.0), 2),
            'odds_draw': round(np.random.uniform(2.5, 5.0), 2),
            'odds_away': round(np.random.uniform(1.5, 4.0), 2),
            'odds_over_2_5': round(np.random.uniform(1.5, 2.5), 2),
            'odds_under_2_5': round(np.random.uniform(1.5, 2.5), 2),
            'odds_btts_yes': round(np.random.uniform(1.5, 2.5), 2),
            'odds_btts_no': round(np.random.uniform(1.5, 2.5), 2),
            'over_2_5': 1 if (home_goals + away_goals) > 2.5 else 0,
            'btts': 1 if (home_goals > 0 and away_goals > 0) else 0
        }
        
        new_matches.append(match)
    
    new_matches_df = pd.DataFrame(new_matches)
    
    # Add matches to learner
    learner.add_new_matches_batch(new_matches_df)
    
    # Show buffer stats
    stats = learner.get_buffer_stats()
    print(f"\nBuffer Statistics:")
    print(f"  Total matches: {stats['count']}")
    print(f"  Home wins: {stats['home_wins']}")
    print(f"  Draws: {stats['draws']}")
    print(f"  Away wins: {stats['away_wins']}")
    print(f"  Avg goals: {stats['avg_goals']:.2f}")
    
    # Retrain model
    print("\nRetraining model with new data...")
    metrics = learner.retrain_model(force=True)
    
    if metrics:
        print(f"\nNew model accuracy: {metrics['accuracy']:.4f}")
        print(f"New model log loss: {metrics['log_loss']:.4f}")
    
    print("\nOnline learning simulation complete!")


if __name__ == "__main__":
    simulate_online_learning(n_new_matches=100)
