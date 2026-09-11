# UrbanFlow - Smart Fleet Rebalancing & Driver Repositioning

## Live Dashboard

Explore the interactive UrbanFlow dashboard:

## Live Dashboard

Explore the interactive UrbanFlow dashboard:

https://urbanflow-fleet-intelligence.streamlit.app/Mobility_Insights

UrbanFlow is a data-driven urban mobility analytics and decision-support
system developed for Datathon 2026.

The solution analyzes large-scale taxi trip data and provides:

- Fare prediction
- ETA prediction
- 24–72 hour taxi demand forecasting
- Taxi hotspot and OD flow analysis
- Mobility clustering
- Fleet balance monitoring
- ETA-based driver repositioning recommendations
- Interactive Streamlit management dashboard

## Dashboard Modules

1. Executive Overview
2. Fleet Balance
3. Driver Repositioning
4. Demand Forecast
5. Mobility Insights

## Technologies

- Python
- Pandas
- NumPy
- Scikit-learn
- CatBoost
- Streamlit
- Plotly
- Joblib

## Key Results

### Fare Prediction

- MAE: 6.50
- RMSE: 11.07
- R²: 0.600

### ETA Prediction

- MAE: 4.65 minutes
- RMSE: 7.48 minutes
- R²: 0.702

### Demand Forecasting

- Recursive 72-hour MAE: 13.46 pickups
- Recursive 72-hour R²: 0.939

### Driver Repositioning Validation

- Historical decision hours tested: 112
- Recommendations evaluated: 2,430
- Historical recommendation support: 98.19%

The 98.19% figure means the recommended destination subsequently
showed stronger observed demand pressure than the driver's current
zone. It does not represent guaranteed passenger pickup probability.

## Run the UrbanFlow Dashboard

### Install dependencies
From the project root:
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py

### If it does not open automatically, visit:
http://localhost:8501

### Windows Quick Start
After installing the dependencies, double-click:
run_dashboard.bat

### Dashboard Modules
Executive Overview
Fleet Balance
Driver Repositioning
Demand Forecast
Mobility Insights
