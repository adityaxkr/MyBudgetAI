# utils.py

import pandas as pd
import numpy as np
import joblib
import os

# Load the model and encoder from the model folder
model_path = os.path.join("model", "xgboost_model.pkl")
encoder_path = os.path.join("model", "label_encoder.pkl")

xgb_model = joblib.load(model_path)
label_encoder = joblib.load(encoder_path)

def compare_with_budget(df, budget_dict):
    results = []
    overspent = []

    for category in df['Category'].unique():
        actual = df[df['Category'] == category]['Amount'].sum()
        budget = budget_dict.get(category, 0)
        diff = actual - budget
        status = 'Under Budget' if diff <= 0 else 'Over Budget'

        if status == 'Over Budget':
            overspent.append(category)

        results.append({
            'Category': category,
            'Actual': actual,
            'Budget': budget,
            'Difference': diff,
            'Status': status
        })

    return pd.DataFrame(results), overspent


def generate_recommendations(df):
    insights = []
    for _, row in df.iterrows():
        if row['Status'] == 'Over Budget':
            # Humorous suggestions for cutting expenses
            cut_suggestions = {
                'Food': [
                    "Time to channel your inner chef and cook at home! 🍳",
                    "Your wallet is crying more than your taste buds will! 😢",
                    "Remember: instant noodles are a student's best friend! 🍜"
                ],
                'Transport': [
                    "Your car is burning money faster than fuel! 🚗💨",
                    "Time to rediscover the joy of walking! 🚶‍♂️",
                    "Public transport: where you save money and make new friends! 🚌"
                ],
                'Entertainment': [
                    "Netflix and chill? More like Netflix and bills! 📺",
                    "Your entertainment budget is more dramatic than the shows you watch! 🎭",
                    "Time to explore free entertainment - like watching paint dry! 🎨"
                ],
                'Shopping': [
                    "Your shopping cart is heavier than your wallet! 🛒",
                    "Remember: window shopping is free! 👀",
                    "Your credit card is giving you the side-eye! 👀"
                ],
                'default': [
                    "Your expenses are growing faster than a teenager! 📈",
                    "Time to play 'find the unnecessary expense'! 🔍",
                    "Your budget needs a diet! 🥗"
                ]
            }
            
            # Get category-specific suggestion or use default
            suggestions = cut_suggestions.get(row['Category'], cut_suggestions['default'])
            random_suggestion = np.random.choice(suggestions)
            
            insights.append(f"⚠️ You overspent ₹{row['Difference']:.2f} in '{row['Category']}'. {random_suggestion}")
        else:
            # Investment suggestions for under-budget categories
            invest_suggestions = {
                'Food': "Consider investing in a good cookbook or cooking classes! 📚",
                'Transport': "Great! Maybe invest in a bicycle or public transport pass! 🚲",
                'Utilities': "Smart savings! Consider investing in energy-efficient appliances! 💡",
                'Entertainment': "Perfect! Time to invest in some good books or online courses! 📚",
                'Shopping': "Impressive! Consider investing in quality items that last longer! 🛍️",
                'Health': "Excellent! Consider investing in a gym membership or health insurance! 💪",
                'default': "Great job! Consider investing this amount in your future! 🚀"
            }
            
            suggestion = invest_suggestions.get(row['Category'], invest_suggestions['default'])
            insights.append(f"✅ You saved ₹{abs(row['Difference']):.2f} in '{row['Category']}'. {suggestion}")
    
    # Add overall financial health message
    total_savings = df[df['Status'] == 'Under Budget']['Difference'].sum()
    total_overspending = abs(df[df['Status'] == 'Over Budget']['Difference'].sum())
    
    if total_savings > total_overspending:
        insights.append(f"🌟 Overall, you're doing great! You've saved ₹{total_savings - total_overspending:.2f} this month. Keep up the good work! 💪")
    elif total_overspending > total_savings:
        insights.append(f"💡 You're overspending by ₹{total_overspending - total_savings:.2f} overall. Time to tighten those purse strings! 🎯")
    else:
        insights.append("⚖️ You're perfectly balanced! But remember, even small savings can grow into big opportunities! 🌱")
    
    return insights

def categorize_expenses(df):
    # Use the ML model if available, otherwise fallback to rule-based
    try:
        descriptions = df['Description'].astype(str)
        encoded_input = label_encoder.transform(descriptions)
        predictions = xgb_model.predict(encoded_input.reshape(-1, 1))
        df['Category'] = predictions
        return df
    except Exception as e:
        print("ML model fallback due to:", str(e))
        # Rule-based fallback
        category_keywords = {
            'Food': ['restaurant', 'cafe', 'groceries', 'dining'],
            'Transport': ['uber', 'ola', 'fuel', 'transport'],
            'Utilities': ['electricity', 'water', 'gas', 'internet'],
            'Entertainment': ['movie', 'netflix', 'concert', 'show'],
            'Shopping': ['amazon', 'flipkart', 'shopping', 'store'],
            'Health': ['pharmacy', 'doctor', 'hospital', 'medicine'],
            'Other': []
        }

        def assign_category(description):
            desc = str(description).lower()
            for category, keywords in category_keywords.items():
                if any(keyword in desc for keyword in keywords):
                    return category
            return 'Other'

        df['Category'] = df['Description'].apply(assign_category)
        return df