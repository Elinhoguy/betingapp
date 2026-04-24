"""
Streamlit Web Application for Sports Betting Predictions
Interactive dashboard for match analysis, predictions, and value bets
"""

import streamlit as st
import pandas as pd
import numpy as np
import joblib
from datetime import datetime
import os

# Import custom modules
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.model import SportsPredictionModel, ValueBetDetector


# Page configuration
st.set_page_config(
    page_title="Sports Betting AI",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .value-bet-high {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
    }
    .value-bet-medium {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
    }
    .value-bet-low {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_model():
    """Load trained model"""
    model = SportsPredictionModel(use_tensorflow=False)
    try:
        model.load('models/prediction_model.joblib')
        return model
    except FileNotFoundError:
        st.error("Model not found. Please train the model first.")
        return None


@st.cache_data
def load_data():
    """Load historical data"""
    try:
        df = pd.read_csv('data/historical_matches.csv')
        return df
    except FileNotFoundError:
        return None


def main():
    # Sidebar navigation
    st.sidebar.title("🏆 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["🏠 Dashboard", "📊 Match Analyzer", "💰 Value Bets", "📈 Model Performance"]
    )
    
    # Load model and data
    model = load_model()
    df = load_data()
    
    if df is None:
        st.error("Data not found. Please generate training data first.")
        return
    
    # Dashboard Page
    if page == "🏠 Dashboard":
        show_dashboard(df, model)
    
    # Match Analyzer Page
    elif page == "📊 Match Analyzer":
        show_match_analyzer(df, model)
    
    # Value Bets Page
    elif page == "💰 Value Bets":
        show_value_bets(df, model)
    
    # Model Performance Page
    elif page == "📈 Model Performance":
        show_model_performance(df, model)


def show_dashboard(df, model):
    """Display main dashboard"""
    
    st.markdown('<p class="main-header">⚽ Sports Betting AI Platform</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Matches Analyzed",
            value=f"{len(df):,}",
            delta=None
        )
    
    with col2:
        home_wins = len(df[df['result'] == 0])
        st.metric(
            label="Home Win Rate",
            value=f"{home_wins/len(df)*100:.1f}%",
            delta=None
        )
    
    with col3:
        draws = len(df[df['result'] == 1])
        st.metric(
            label="Draw Rate",
            value=f"{draws/len(df)*100:.1f}%",
            delta=None
        )
    
    with col4:
        away_wins = len(df[df['result'] == 2])
        st.metric(
            label="Away Win Rate",
            value=f"{away_wins/len(df)*100:.1f}%",
            delta=None
        )
    
    st.markdown("---")
    
    # Recent matches section
    st.subheader("📅 Recent Matches")
    
    recent_matches = df.tail(10).reset_index(drop=True)
    
    # Display recent matches with predictions
    if model:
        predictions, probabilities = model.predict(recent_matches)
        recent_matches['predicted_result'] = predictions
        recent_matches['home_win_prob'] = probabilities[:, 0]
        recent_matches['draw_prob'] = probabilities[:, 1]
        recent_matches['away_win_prob'] = probabilities[:, 2]
        
        # Format display
        display_df = recent_matches[[
            'date', 'home_team', 'away_team', 
            'home_goals', 'away_goals', 'predicted_result',
            'home_win_prob', 'draw_prob', 'away_win_prob'
        ]].copy()
        
        display_df['predicted_result'] = display_df['predicted_result'].map({
            0: '🏠 Home', 1: '🤝 Draw', 2: '✈️ Away'
        })
        
        display_df.columns = [
            'Date', 'Home Team', 'Away Team',
            'Home Goals', 'Away Goals', 'Prediction',
            'Home Win %', 'Draw %', 'Away Win %'
        ]
        
        # Format percentages
        for col in ['Home Win %', 'Draw %', 'Away Win %']:
            display_df[col] = (display_df[col] * 100).round(1).astype(str) + '%'
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    # Latest statistics
    st.markdown("---")
    st.subheader("📊 League Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Average Goals per Match:**")
        avg_goals = (df['home_goals'] + df['away_goals']).mean()
        st.write(f"### {avg_goals:.2f}")
        
        st.write("**Over 2.5 Goals Rate:**")
        over_rate = df['over_2_5'].mean() * 100
        st.write(f"### {over_rate:.1f}%")
    
    with col2:
        st.write("**BTTS Rate:**")
        btts_rate = df['btts'].mean() * 100
        st.write(f"### {btts_rate:.1f}%")
        
        st.write("**Average Home xG:**")
        avg_home_xg = df['home_xg'].mean()
        st.write(f"### {avg_home_xg:.2f}")


def show_match_analyzer(df, model):
    """Display match analyzer tool"""
    
    st.title("📊 Match Analyzer")
    st.markdown("Analyze specific matches and view detailed predictions")
    
    # Team selection
    teams = sorted(df['home_team'].unique())
    
    col1, col2 = st.columns(2)
    
    with col1:
        home_team = st.selectbox("Select Home Team", teams)
    
    with col2:
        away_teams = [t for t in teams if t != home_team]
        away_team = st.selectbox("Select Away Team", away_teams)
    
    # Find historical matches between these teams
    h2h_matches = df[
        ((df['home_team'] == home_team) & (df['away_team'] == away_team)) |
        ((df['home_team'] == away_team) & (df['away_team'] == home_team))
    ]
    
    if len(h2h_matches) > 0:
        st.subheader(f"📜 Head-to-Head History ({len(h2h_matches)} matches)")
        st.dataframe(h2h_matches[['date', 'home_team', 'away_team', 'home_goals', 'away_goals', 'result']], 
                    use_container_width=True, hide_index=True)
    
    # Get most recent match features for prediction demo
    latest_match = df[(df['home_team'] == home_team) & (df['away_team'] == away_team)]
    
    if len(latest_match) == 0:
        # Create a synthetic match for demonstration
        st.info("No historical match found. Creating prediction based on team statistics.")
        
        # Get team averages
        home_stats = df[df['home_team'] == home_team][[
            'home_xg', 'home_shots', 'home_shots_on_target', 
            'home_possession', 'form_home_last5'
        ]].mean()
        
        away_stats = df[df['away_team'] == away_team][[
            'away_xg', 'away_shots', 'away_shots_on_target',
            'away_possession', 'form_away_last5'
        ]].mean()
        
        # Create synthetic match row
        synthetic_match = pd.DataFrame([{
            'match_id': 99999,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'home_team': home_team,
            'away_team': away_team,
            'home_xg': home_stats.get('home_xg', 1.5),
            'away_xg': away_stats.get('away_xg', 1.2),
            'home_shots': int(home_stats.get('home_shots', 12)),
            'away_shots': int(away_stats.get('away_shots', 10)),
            'home_shots_on_target': int(home_stats.get('home_shots_on_target', 4)),
            'away_shots_on_target': int(away_stats.get('away_shots_on_target', 3)),
            'home_possession': home_stats.get('home_possession', 0.5),
            'away_possession': away_stats.get('away_possession', 0.5),
            'form_home_last5': home_stats.get('form_home_last5', 0.5),
            'form_away_last5': away_stats.get('form_away_last5', 0.5),
            'home_goal_diff_avg': 0.0,
            'away_goal_diff_avg': 0.0,
            'home_attacking_strength': 1.0,
            'away_attacking_strength': 1.0,
            'home_defensive_strength': 1.0,
            'away_defensive_strength': 1.0,
            'odds_home': 2.0,
            'odds_draw': 3.5,
            'odds_away': 3.0,
            'odds_over_2_5': 1.8,
            'odds_under_2_5': 2.0,
            'odds_btts_yes': 1.7,
            'odds_btts_no': 2.1
        }])
        
        match_to_predict = synthetic_match
    else:
        match_to_predict = latest_match.tail(1)
    
    # Make prediction
    if model:
        st.subheader("🔮 AI Prediction")
        
        predictions, probabilities = model.predict(match_to_predict)
        proba = probabilities[0]
        
        # Display probabilities
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="Home Win Probability",
                value=f"{proba[0]*100:.1f}%",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Draw Probability",
                value=f"{proba[1]*100:.1f}%",
                delta=None
            )
        
        with col3:
            st.metric(
                label="Away Win Probability",
                value=f"{proba[2]*100:.1f}%",
                delta=None
            )
        
        # Prediction bar chart
        pred_df = pd.DataFrame({
            'Outcome': ['Home Win', 'Draw', 'Away Win'],
            'Probability': [proba[0], proba[1], proba[2]]
        })
        
        st.bar_chart(pred_df.set_index('Outcome'), use_container_width=True)
        
        # Most likely outcome
        most_likely = np.argmax(proba)
        outcome_names = ['Home Win 🏠', 'Draw 🤝', 'Away Win ✈️']
        
        confidence = proba[most_likely]
        confidence_level = "High" if confidence > 0.5 else "Medium" if confidence > 0.35 else "Low"
        
        st.success(f"**Most Likely Outcome:** {outcome_names[most_likely]} (Confidence: {confidence_level})")
        
        # Additional predictions
        st.subheader("📈 Additional Markets")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Over/Under estimation
            total_xg = match_to_predict['home_xg'].values[0] + match_to_predict['away_xg'].values[0]
            over_prob = 1 / (1 + np.exp(-(total_xg - 2.5)))
            
            st.write(f"**Over 2.5 Goals Probability:** {over_prob*100:.1f}%")
            st.progress(min(over_prob, 1.0))
        
        with col2:
            # BTTS estimation
            home_xg = match_to_predict['home_xg'].values[0]
            away_xg = match_to_predict['away_xg'].values[0]
            btts_prob = (1 - np.exp(-home_xg)) * (1 - np.exp(-away_xg))
            
            st.write(f"**BTTS Probability:** {btts_prob*100:.1f}%")
            st.progress(min(btts_prob, 1.0))


def show_value_bets(df, model):
    """Display value bet opportunities"""
    
    st.title("💰 Value Bet Detector")
    st.markdown("Find bets where the model's probability exceeds bookmaker odds")
    
    if not model:
        st.error("Model not loaded")
        return
    
    # Select recent matches to analyze
    st.subheader("📅 Select Analysis Period")
    
    n_matches = st.slider("Number of recent matches to analyze", 50, 500, 100)
    recent_matches = df.tail(n_matches).reset_index(drop=True)
    
    # Get predictions
    predictions, probabilities = model.predict(recent_matches)
    
    # Detect value bets
    detector = ValueBetDetector(min_value_threshold=0.05)
    value_bets = detector.detect_value_bets(recent_matches, probabilities)
    
    if len(value_bets) == 0:
        st.info("No value bets found with current threshold")
        return
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Total Value Bets Found",
            value=len(value_bets)
        )
    
    with col2:
        high_confidence = len(value_bets[value_bets['confidence'] == 'high'])
        st.metric(
            label="High Confidence Bets",
            value=high_confidence
        )
    
    with col3:
        avg_edge = value_bets['edge_percentage'].mean()
        st.metric(
            label="Average Edge %",
            value=f"{avg_edge:.1f}%"
        )
    
    # Filter by confidence
    st.subheader("🔍 Filters")
    
    confidence_filter = st.multiselect(
        "Select Confidence Levels",
        options=['high', 'medium', 'low'],
        default=['high', 'medium', 'low']
    )
    
    bet_type_filter = st.multiselect(
        "Select Bet Types",
        options=value_bets['bet_type'].unique(),
        default=value_bets['bet_type'].unique()
    )
    
    # Apply filters
    filtered_bets = value_bets[
        (value_bets['confidence'].isin(confidence_filter)) &
        (value_bets['bet_type'].isin(bet_type_filter))
    ]
    
    st.subheader(f"📋 Value Bet Opportunities ({len(filtered_bets)} shown)")
    
    if len(filtered_bets) > 0:
        # Sort by edge percentage
        filtered_bets = filtered_bets.sort_values('edge_percentage', ascending=False)
        
        # Display as cards
        for idx, bet in filtered_bets.head(20).iterrows():
            confidence_color = {
                'high': 'value-bet-high',
                'medium': 'value-bet-medium',
                'low': 'value-bet-low'
            }[bet['confidence']]
            
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                
                with col1:
                    st.write(f"**{bet['home_team']} vs {bet['away_team']}**")
                    st.write(f"📅 {bet['date']} | 🎯 {bet['selection']} ({bet['bet_type']})")
                
                with col2:
                    st.write(f"Model: {bet['model_probability']*100:.1f}%")
                
                with col3:
                    st.write(f"Bookie: {bet['bookmaker_probability']*100:.1f}%")
                
                with col4:
                    st.write(f"Edge: **{bet['edge_percentage']:.1f}%**")
                    st.write(f"Odds: {bet['odds']}")
                
                st.markdown(f"<div class='{confidence_color}' style='padding: 5px; border-radius: 5px; margin-bottom: 10px;'>", 
                           unsafe_allow_html=True)
                st.write(f"Confidence: {bet['confidence'].upper()}")
                st.markdown("</div>", unsafe_allow_html=True)
                st.divider()
        
        # Download button
        csv = filtered_bets.to_csv(index=False)
        st.download_button(
            label="📥 Download Value Bets as CSV",
            data=csv,
            file_name=f"value_bets_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )


def show_model_performance(df, model):
    """Display model performance metrics"""
    
    st.title("📈 Model Performance")
    st.markdown("Track model accuracy, ROI simulation, and betting performance")
    
    if not model:
        st.error("Model not loaded")
        return
    
    # Split data for testing
    test_data = df.tail(1000).reset_index(drop=True)
    
    # Get predictions
    predictions, probabilities = model.predict(test_data)
    
    # Calculate accuracy
    correct_predictions = (predictions == test_data['result'].values).sum()
    accuracy = correct_predictions / len(test_data)
    
    st.subheader("🎯 Prediction Accuracy")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Overall Accuracy",
            value=f"{accuracy*100:.1f}%",
            delta=None
        )
    
    with col2:
        # Home win accuracy
        home_mask = test_data['result'] == 0
        home_correct = (predictions[home_mask] == 0).sum()
        home_accuracy = home_correct / home_mask.sum() if home_mask.sum() > 0 else 0
        st.metric(
            label="Home Win Accuracy",
            value=f"{home_accuracy*100:.1f}%",
            delta=None
        )
    
    with col3:
        # Away win accuracy
        away_mask = test_data['result'] == 2
        away_correct = (predictions[away_mask] == 2).sum()
        away_accuracy = away_correct / away_mask.sum() if away_mask.sum() > 0 else 0
        st.metric(
            label="Away Win Accuracy",
            value=f"{away_accuracy*100:.1f}%",
            delta=None
        )
    
    # Confusion matrix visualization
    st.subheader("📊 Prediction Distribution")
    
    pred_dist = pd.DataFrame({
        'Actual': ['Home Win', 'Draw', 'Away Win'],
        'Predicted Home': [(predictions[test_data['result'] == i] == 0).sum() for i in range(3)],
        'Predicted Draw': [(predictions[test_data['result'] == i] == 1).sum() for i in range(3)],
        'Predicted Away': [(predictions[test_data['result'] == i] == 2).sum() for i in range(3)]
    })
    
    st.dataframe(pred_dist, use_container_width=True, hide_index=True)
    
    # ROI Simulation
    st.subheader("💰 Simulated Betting Performance")
    
    st.markdown("**Strategy:** Bet on highest probability outcome with flat stakes")
    
    # Simulate betting
    stake = 10  # Units per bet
    bankroll = 1000
    bankroll_history = [bankroll]
    
    for idx, row in test_data.iterrows():
        pred = predictions[idx]
        proba = probabilities[idx]
        
        # Only bet if confidence > 40%
        if max(proba) > 0.4:
            if pred == row['result']:
                # Won bet
                if pred == 0:
                    odds = row['odds_home']
                elif pred == 1:
                    odds = row['odds_draw']
                else:
                    odds = row['odds_away']
                
                profit = stake * (odds - 1)
                bankroll += profit
            else:
                # Lost bet
                bankroll -= stake
            
            bankroll_history.append(bankroll)
    
    total_profit = bankroll - 1000
    roi = (total_profit / (stake * len(test_data))) * 100
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Final Bankroll",
            value=f"{bankroll:.0f} units",
            delta=f"{total_profit:+.0f}"
        )
    
    with col2:
        st.metric(
            label="Total Profit/Loss",
            value=f"{total_profit:+.0f} units",
            delta=None
        )
    
    with col3:
        st.metric(
            label="ROI",
            value=f"{roi:.1f}%",
            delta=None
        )
    
    # Bankroll history chart
    if len(bankroll_history) > 1:
        st.subheader("📈 Bankroll Growth")
        
        bankroll_df = pd.DataFrame({
            'Match': range(len(bankroll_history)),
            'Bankroll': bankroll_history
        })
        
        st.line_chart(bankroll_df.set_index('Match'), use_container_width=True)
    
    # Model calibration
    st.subheader("🎲 Probability Calibration")
    
    # Group predictions by probability ranges
    proba_ranges = [0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    calibration_data = []
    
    for i in range(len(proba_ranges) - 1):
        mask = (probabilities.max(axis=1) >= proba_ranges[i]) & \
               (probabilities.max(axis=1) < proba_ranges[i+1])
        
        if mask.sum() > 0:
            avg_proba = probabilities[mask].max(axis=1).mean()
            actual_accuracy = (predictions[mask] == test_data['result'].values[mask]).mean()
            
            calibration_data.append({
                'Predicted Probability': f"{avg_proba:.2f}",
                'Actual Accuracy': f"{actual_accuracy:.2f}",
                'Sample Size': int(mask.sum())
            })
    
    if calibration_data:
        cal_df = pd.DataFrame(calibration_data)
        st.dataframe(cal_df, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
