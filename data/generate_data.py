"""
Data Generator for Sports Betting Prediction System
Generates synthetic historical match data with realistic features
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_historical_data(n_matches=5000, n_teams=40):
    """Generate synthetic historical match data"""
    
    np.random.seed(42)
    random.seed(42)
    
    # Generate team names and base attributes
    teams = [f"Team_{i}" for i in range(1, n_teams + 1)]
    team_attributes = {}
    
    for team in teams:
        team_attributes[team] = {
            'base_attack': np.random.uniform(0.8, 1.5),
            'base_defense': np.random.uniform(0.8, 1.5),
            'home_advantage': np.random.uniform(1.05, 1.20),
            'form_trend': np.random.uniform(-0.1, 0.1)
        }
    
    matches = []
    start_date = datetime(2020, 1, 1)
    
    for i in range(n_matches):
        # Select home and away teams
        home_team = random.choice(teams)
        away_team = random.choice([t for t in teams if t != home_team])
        
        # Calculate date
        match_date = start_date + timedelta(days=i * 0.5)
        
        # Get team attributes
        home_attr = team_attributes[home_team]
        away_attr = team_attributes[away_team]
        
        # Calculate expected goals (xG)
        home_xg = home_attr['base_attack'] * away_attr['base_defense'] * home_attr['home_advantage']
        away_xg = away_attr['base_attack'] * home_attr['base_defense']
        
        # Add some noise
        home_xg *= np.random.uniform(0.7, 1.3)
        away_xg *= np.random.uniform(0.7, 1.3)
        
        # Generate actual goals from Poisson distribution
        home_goals = np.random.poisson(home_xg)
        away_goals = np.random.poisson(away_xg)
        
        # Calculate match statistics
        home_shots = int(np.random.poisson(home_xg * 3))
        away_shots = int(np.random.poisson(away_xg * 3))
        home_shots_on_target = int(np.random.binomial(home_shots, 0.35))
        away_shots_on_target = int(np.random.binomial(away_shots, 0.35))
        
        home_possession = np.random.uniform(0.35, 0.65)
        away_possession = 1 - home_possession
        
        # Determine result
        if home_goals > away_goals:
            result = 0  # Home win
        elif home_goals == away_goals:
            result = 1  # Draw
        else:
            result = 2  # Away win
        
        # Generate bookmaker odds with margin
        true_prob_home = home_xg / (home_xg + away_xg + 0.5)
        true_prob_draw = 0.5 / (home_xg + away_xg + 0.5)
        true_prob_away = away_xg / (home_xg + away_xg + 0.5)
        
        # Add bookmaker margin (overround)
        margin = 1.05
        odds_home = 1 / (true_prob_home * margin)
        odds_draw = 1 / (true_prob_draw * margin)
        odds_away = 1 / (true_prob_away * margin)
        
        # Over/Under odds
        total_goals = home_goals + away_goals
        over_under_line = 2.5
        over_prob = 1 / (1 + np.exp(-(total_goals - over_under_line)))
        over_odds = 1 / (over_prob * margin)
        under_odds = 1 / ((1 - over_prob) * margin)
        
        # BTTS odds
        btts = 1 if (home_goals > 0 and away_goals > 0) else 0
        btts_prob = 0.5 + (home_xg * away_xg) / 10
        btts_yes_odds = 1 / (btts_prob * margin)
        btts_no_odds = 1 / ((1 - btts_prob) * margin)
        
        match_data = {
            'match_id': i + 1,
            'date': match_date.strftime('%Y-%m-%d'),
            'home_team': home_team,
            'away_team': away_team,
            'home_goals': home_goals,
            'away_goals': away_goals,
            'result': result,
            'home_xg': round(home_xg, 2),
            'away_xg': round(away_xg, 2),
            'home_shots': home_shots,
            'away_shots': away_shots,
            'home_shots_on_target': home_shots_on_target,
            'away_shots_on_target': away_shots_on_target,
            'home_possession': round(home_possession, 2),
            'away_possession': round(away_possession, 2),
            'odds_home': round(odds_home, 2),
            'odds_draw': round(odds_draw, 2),
            'odds_away': round(odds_away, 2),
            'odds_over_2_5': round(over_odds, 2),
            'odds_under_2_5': round(under_odds, 2),
            'odds_btts_yes': round(btts_yes_odds, 2),
            'odds_btts_no': round(btts_no_odds, 2),
            'over_2_5': 1 if total_goals > 2.5 else 0,
            'btts': btts
        }
        
        matches.append(match_data)
    
    df = pd.DataFrame(matches)
    return df, teams, team_attributes


def add_form_features(df, teams, team_attributes, window_size=5):
    """Add rolling form features for each team"""
    
    df = df.sort_values('date').reset_index(drop=True)
    
    # Initialize form columns
    df['form_home_last5'] = 0.0
    df['form_away_last5'] = 0.0
    df['home_goal_diff_avg'] = 0.0
    df['away_goal_diff_avg'] = 0.0
    df['home_attacking_strength'] = 0.0
    df['away_attacking_strength'] = 0.0
    df['home_defensive_strength'] = 0.0
    df['away_defensive_strength'] = 0.0
    
    for idx, row in df.iterrows():
        if idx < window_size:
            continue
            
        home_team = row['home_team']
        away_team = row['away_team']
        
        # Get last matches for home team
        recent_matches = df.iloc[idx-window_size:idx]
        
        home_form_points = 0
        home_goals_scored = 0
        home_goals_conceded = 0
        away_form_points = 0
        away_goals_scored = 0
        away_goals_conceded = 0
        
        for _, match in recent_matches.iterrows():
            # Home team recent performance
            if match['home_team'] == home_team:
                home_goals_scored += match['home_goals']
                home_goals_conceded += match['away_goals']
                if match['result'] == 0:
                    home_form_points += 3
                elif match['result'] == 1:
                    home_form_points += 1
            elif match['away_team'] == home_team:
                home_goals_scored += match['away_goals']
                home_goals_conceded += match['home_goals']
                if match['result'] == 2:
                    home_form_points += 3
                elif match['result'] == 1:
                    home_form_points += 1
            
            # Away team recent performance
            if match['home_team'] == away_team:
                away_goals_scored += match['home_goals']
                away_goals_conceded += match['away_goals']
                if match['result'] == 0:
                    away_form_points += 3
                elif match['result'] == 1:
                    away_form_points += 1
            elif match['away_team'] == away_team:
                away_goals_scored += match['away_goals']
                away_goals_conceded += match['home_goals']
                if match['result'] == 2:
                    away_form_points += 3
                elif match['result'] == 1:
                    away_form_points += 1
        
        # Calculate form metrics
        df.loc[idx, 'form_home_last5'] = home_form_points / (window_size * 3)
        df.loc[idx, 'form_away_last5'] = away_form_points / (window_size * 3)
        df.loc[idx, 'home_goal_diff_avg'] = (home_goals_scored - home_goals_conceded) / window_size
        df.loc[idx, 'away_goal_diff_avg'] = (away_goals_scored - away_goals_conceded) / window_size
        df.loc[idx, 'home_attacking_strength'] = home_goals_scored / window_size
        df.loc[idx, 'away_attacking_strength'] = away_goals_scored / window_size
        df.loc[idx, 'home_defensive_strength'] = home_goals_conceded / window_size
        df.loc[idx, 'away_defensive_strength'] = away_goals_conceded / window_size
    
    return df


if __name__ == "__main__":
    print("Generating historical match data...")
    df, teams, team_attributes = generate_historical_data(n_matches=5000, n_teams=40)
    
    print("Adding form features...")
    df = add_form_features(df, teams, team_attributes)
    
    # Save to CSV
    df.to_csv('data/historical_matches.csv', index=False)
    print(f"Data saved to data/historical_matches.csv")
    print(f"Total matches: {len(df)}")
    print(f"Columns: {df.columns.tolist()}")
    print("\nSample data:")
    print(df.head())
