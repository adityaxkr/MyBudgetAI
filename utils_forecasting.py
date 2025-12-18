# utils_forecasting.py

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime

def prepare_monthly_data(df):
    df['Date'] = pd.to_datetime(df['Date'])
    df['Month'] = df['Date'].dt.to_period('M')
    monthly_data = df.groupby(['Month', 'Category'])['Amount'].sum().reset_index()
    monthly_data['Month'] = monthly_data['Month'].dt.to_timestamp()
    return monthly_data

def forecast_next_month_expenses(monthly_data):
    forecasts = []
    
    for category in monthly_data['Category'].unique():
        cat_data = monthly_data[monthly_data['Category'] == category].sort_values('Month')

        # Convert month to numeric time index
        cat_data['TimeIndex'] = np.arange(len(cat_data))

        # Apply Linear Regression
        X = cat_data[['TimeIndex']]
        y = cat_data['Amount']

        if len(X) < 2:
            predicted = y.iloc[-1] if len(y) > 0 else 0  # fallback
        else:
            model = LinearRegression()
            model.fit(X, y)
            next_time_index = np.array([[len(cat_data)]])
            predicted = model.predict(next_time_index)[0]

        forecasts.append({
            'Category': category,
            'Predicted_Next_Month': round(predicted, 2)
        })

    return pd.DataFrame(forecasts)
