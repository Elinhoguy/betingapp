"""
Deep Learning Model for Sports Match Prediction
Multi-class classification for 1X2 outcomes with multi-task learning support
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, log_loss, brier_score_loss, classification_report
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

# Try to import TensorFlow, fall back to sklearn if not available
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, models, callbacks
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("TensorFlow not available, using sklearn MLPClassifier as fallback")
    from sklearn.neural_network import MLPClassifier


class SportsPredictionModel:
    """
    Deep Learning model for predicting sports match outcomes
    Supports 1X2, Over/Under, and BTTS predictions
    """
    
    def __init__(self, use_tensorflow=True):
        self.use_tensorflow = use_tensorflow and TENSORFLOW_AVAILABLE
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.model = None
        self.feature_columns = None
        self.class_names = ['home_win', 'draw', 'away_win']
        
    def prepare_features(self, df):
        """Prepare features for model training"""
        
        # Define feature columns
        self.feature_columns = [
            'home_xg', 'away_xg',
            'home_shots', 'away_shots',
            'home_shots_on_target', 'away_shots_on_target',
            'home_possession', 'away_possession',
            'form_home_last5', 'form_away_last5',
            'home_goal_diff_avg', 'away_goal_diff_avg',
            'home_attacking_strength', 'away_attacking_strength',
            'home_defensive_strength', 'away_defensive_strength'
        ]
        
        # Encode categorical variables
        le_home = LabelEncoder()
        le_away = LabelEncoder()
        
        # Fit on all teams
        all_teams = pd.concat([df['home_team'], df['away_team']]).unique()
        le_home.fit(all_teams)
        le_away.fit(all_teams)
        
        self.label_encoders['home_team'] = le_home
        self.label_encoders['away_team'] = le_away
        
        # Create features DataFrame
        X = df[self.feature_columns].copy()
        
        # Add encoded team features (optional - can improve model)
        # X['home_team_encoded'] = le_home.transform(df['home_team'])
        # X['away_team_encoded'] = le_away.transform(df['away_team'])
        
        return X
    
    def build_tensorflow_model(self, input_dim, output_dim=3):
        """Build TensorFlow/Keras neural network model"""
        
        model = models.Sequential([
            layers.Input(shape=(input_dim,)),
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.2),
            layers.Dense(32, activation='relu'),
            layers.Dropout(0.1),
            layers.Dense(output_dim, activation='softmax')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy', keras.metrics.KLDivergence()]
        )
        
        return model
    
    def fit(self, df, epochs=50, batch_size=32, validation_split=0.2):
        """Train the model on historical data"""
        
        # Prepare features
        X = self.prepare_features(df)
        y = df['result'].values
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Convert labels to one-hot encoding
        y_onehot = np.zeros((len(y), 3))
        for i, label in enumerate(y):
            y_onehot[i, label] = 1
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X_scaled, y_onehot, test_size=validation_split, random_state=42, stratify=y
        )
        
        if self.use_tensorflow:
            # Build and train TensorFlow model
            self.model = self.build_tensorflow_model(X_train.shape[1])
            
            early_stopping = callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            )
            
            history = self.model.fit(
                X_train, y_train,
                epochs=epochs,
                batch_size=batch_size,
                validation_data=(X_val, y_val),
                callbacks=[early_stopping],
                verbose=1
            )
            
            # Evaluate
            y_pred_proba = self.model.predict(X_val)
            y_pred = np.argmax(y_pred_proba, axis=1)
            y_val_labels = np.argmax(y_val, axis=1)
            
        else:
            # Use sklearn MLPClassifier as fallback
            self.model = MLPClassifier(
                hidden_layer_sizes=(128, 64, 32),
                activation='relu',
                solver='adam',
                max_iter=500,
                early_stopping=True,
                validation_fraction=validation_split,
                random_state=42
            )
            
            self.model.fit(X_train, np.argmax(y_train, axis=1))
            
            y_pred_proba = self.model.predict_proba(X_val)
            y_pred = self.model.predict(X_val)
            y_val_labels = np.argmax(y_val, axis=1)
        
        # Calculate metrics
        accuracy = accuracy_score(y_val_labels, y_pred)
        logloss = log_loss(y_val, y_pred_proba)
        
        print(f"\n{'='*50}")
        print("MODEL TRAINING COMPLETE")
        print(f"{'='*50}")
        print(f"Validation Accuracy: {accuracy:.4f}")
        print(f"Log Loss: {logloss:.4f}")
        print(f"Classification Report:\n{classification_report(y_val_labels, y_pred, target_names=self.class_names)}")
        
        return {
            'accuracy': accuracy,
            'log_loss': logloss,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
    
    def predict(self, df):
        """Predict match outcomes"""
        
        X = self.prepare_features(df)
        X_scaled = self.scaler.transform(X)
        
        if self.use_tensorflow:
            proba = self.model.predict(X_scaled)
        else:
            proba = self.model.predict_proba(X_scaled)
        
        predictions = np.argmax(proba, axis=1)
        
        return predictions, proba
    
    def predict_proba(self, df):
        """Get prediction probabilities"""
        _, proba = self.predict(df)
        return proba
    
    def save(self, filepath='models/prediction_model.joblib'):
        """Save model to disk"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns,
            'class_names': self.class_names
        }
        
        if self.use_tensorflow and self.model:
            self.model.save(filepath.replace('.joblib', '.keras'))
            model_data['use_tensorflow'] = True
        elif self.model:
            model_data['sklearn_model'] = self.model
            model_data['use_tensorflow'] = False
        
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load(self, filepath='models/prediction_model.joblib'):
        """Load model from disk"""
        
        model_data = joblib.load(filepath)
        
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_columns = model_data['feature_columns']
        self.class_names = model_data.get('class_names', self.class_names)
        
        if model_data.get('use_tensorflow', False):
            if TENSORFLOW_AVAILABLE:
                keras_filepath = filepath.replace('.joblib', '.keras')
                self.model = keras.models.load_model(keras_filepath)
            else:
                raise ImportError("TensorFlow required to load this model but not available")
        else:
            self.model = model_data.get('sklearn_model')
        
        self.use_tensorflow = model_data.get('use_tensorflow', False)
        print(f"Model loaded from {filepath}")


class ValueBetDetector:
    """
    Detect value bets by comparing model probabilities with bookmaker odds
    """
    
    def __init__(self, min_value_threshold=0.05):
        self.min_value_threshold = min_value_threshold
        
    def calculate_implied_probability(self, odds):
        """Calculate implied probability from odds"""
        return 1 / odds
    
    def detect_value_bets(self, df, model_probabilities):
        """
        Detect value bets based on model vs bookmaker probabilities
        
        Returns dataframe with value bet opportunities
        """
        
        value_bets = []
        
        for idx, row in df.iterrows():
            proba = model_probabilities[idx]
            
            # 1X2 value bets
            for outcome_idx, outcome_name in enumerate(['home_win', 'draw', 'away_win']):
                odds_col = f'odds_{outcome_name.split("_")[0] if outcome_name != "draw" else "draw"}'
                if outcome_name == 'home_win':
                    odds_col = 'odds_home'
                elif outcome_name == 'away_win':
                    odds_col = 'odds_away'
                
                model_prob = proba[outcome_idx]
                bookmaker_prob = self.calculate_implied_probability(row[odds_col])
                value = model_prob - bookmaker_prob
                
                if value > self.min_value_threshold:
                    confidence_level = 'high' if value > 0.15 else 'medium' if value > 0.10 else 'low'
                    
                    value_bets.append({
                        'match_id': row['match_id'],
                        'home_team': row['home_team'],
                        'away_team': row['away_team'],
                        'bet_type': '1X2',
                        'selection': outcome_name,
                        'model_probability': round(model_prob, 4),
                        'bookmaker_probability': round(bookmaker_prob, 4),
                        'value_edge': round(value, 4),
                        'edge_percentage': round(value * 100, 2),
                        'odds': round(row[odds_col], 2),
                        'confidence': confidence_level,
                        'date': row['date']
                    })
            
            # Over/Under value bet
            over_model_prob = self._estimate_over_probability(row, proba)
            over_bookmaker_prob = self.calculate_implied_probability(row['odds_over_2_5'])
            over_value = over_model_prob - over_bookmaker_prob
            
            if over_value > self.min_value_threshold:
                value_bets.append({
                    'match_id': row['match_id'],
                    'home_team': row['home_team'],
                    'away_team': row['away_team'],
                    'bet_type': 'Over/Under',
                    'selection': 'Over 2.5',
                    'model_probability': round(over_model_prob, 4),
                    'bookmaker_probability': round(over_bookmaker_prob, 4),
                    'value_edge': round(over_value, 4),
                    'edge_percentage': round(over_value * 100, 2),
                    'odds': round(row['odds_over_2_5'], 2),
                    'confidence': 'high' if over_value > 0.15 else 'medium' if over_value > 0.10 else 'low',
                    'date': row['date']
                })
            
            # BTTS value bet
            btts_model_prob = self._estimate_btts_probability(row, proba)
            btts_bookmaker_prob = self.calculate_implied_probability(row['odds_btts_yes'])
            btts_value = btts_model_prob - btts_bookmaker_prob
            
            if btts_value > self.min_value_threshold:
                value_bets.append({
                    'match_id': row['match_id'],
                    'home_team': row['home_team'],
                    'away_team': row['away_team'],
                    'bet_type': 'BTTS',
                    'selection': 'Yes',
                    'model_probability': round(btts_model_prob, 4),
                    'bookmaker_probability': round(btts_bookmaker_prob, 4),
                    'value_edge': round(btts_value, 4),
                    'edge_percentage': round(btts_value * 100, 2),
                    'odds': round(row['odds_btts_yes'], 2),
                    'confidence': 'high' if btts_value > 0.15 else 'medium' if btts_value > 0.10 else 'low',
                    'date': row['date']
                })
        
        return pd.DataFrame(value_bets)
    
    def _estimate_over_probability(self, row, result_proba):
        """Estimate Over 2.5 probability from xG and result probabilities"""
        total_xg = row['home_xg'] + row['away_xg']
        base_prob = 1 / (1 + np.exp(-(total_xg - 2.5)))
        
        # Adjust based on predicted result
        if result_proba[0] > 0.5:  # Home win likely
            base_prob *= 1.1
        elif result_proba[2] > 0.5:  # Away win likely
            base_prob *= 1.05
        
        return min(max(base_prob, 0.1), 0.9)
    
    def _estimate_btts_probability(self, row, result_proba):
        """Estimate BTTS probability from xG"""
        home_xg = row['home_xg']
        away_xg = row['away_xg']
        
        # Probability both teams score
        home_score_prob = 1 - np.exp(-home_xg)
        away_score_prob = 1 - np.exp(-away_xg)
        
        btts_prob = home_score_prob * away_score_prob
        return min(max(btts_prob, 0.1), 0.9)


if __name__ == "__main__":
    # Load data
    print("Loading data...")
    df = pd.read_csv('data/historical_matches.csv')
    
    # Initialize and train model
    print("\nTraining model...")
    model = SportsPredictionModel(use_tensorflow=False)  # Use sklearn for now
    metrics = model.fit(df, epochs=30, batch_size=32)
    
    # Save model
    model.save()
    
    # Detect value bets on recent matches
    print("\nDetecting value bets...")
    recent_matches = df.tail(500).reset_index(drop=True)
    predictions, probabilities = model.predict(recent_matches)
    
    detector = ValueBetDetector(min_value_threshold=0.05)
    value_bets = detector.detect_value_bets(recent_matches, probabilities)
    
    print(f"\nFound {len(value_bets)} value bet opportunities")
    if len(value_bets) > 0:
        print("\nTop value bets:")
        print(value_bets.sort_values('edge_percentage', ascending=False).head(10))
