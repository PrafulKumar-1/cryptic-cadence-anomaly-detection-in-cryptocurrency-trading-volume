import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.seasonal import seasonal_decompose
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Generate synthetic cryptocurrency trading volume data
np.random.seed(42)
dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
base_volume = 1000 + np.sin(np.linspace(0, 10*np.pi, len(dates))) * 500  # Seasonal component
random_noise = np.random.normal(0, 100, len(dates))
volume = base_volume + random_noise
# Introduce some anomalies
anomaly_indices = np.random.choice(len(dates), size=5, replace=False)
volume[anomaly_indices] = volume[anomaly_indices] * 3  # Spikes
anomaly_indices_drop = np.random.choice(len(dates), size=3, replace=False)
volume[anomaly_indices_drop] = volume[anomaly_indices_drop] * 0.2 #Drops
data = pd.DataFrame({'Date': dates, 'Volume': volume})
data.set_index('Date', inplace=True)

# Time series decomposition
decomposition = seasonal_decompose(data['Volume'], model='additive', period=30) # Period set to 30 days
trend = decomposition.trend
seasonal = decomposition.seasonal
residual = decomposition.resid

# Anomaly detection using Isolation Forest
df_residual = pd.DataFrame(residual.dropna())
scaler = StandardScaler()
scaled_residual = scaler.fit_transform(df_residual)

model = IsolationForest(n_estimators=100, contamination='auto', random_state=42)
model.fit(scaled_residual)
anomaly_scores = model.decision_function(scaled_residual)
outliers = model.predict(scaled_residual)

# Add anomaly labels to the original data
data['Residual'] = residual
data['Anomaly'] = 'Normal'
data['Anomaly'].iloc[df_residual.index[outliers == -1]] = 'Anomaly'

# Plotting the results
plt.figure(figsize=(14, 8))

# Plotting the original time series with anomalies highlighted
plt.subplot(2, 1, 1)
plt.plot(data['Volume'], label='Trading Volume')
plt.scatter(data[data['Anomaly'] == 'Anomaly'].index, data[data['Anomaly'] == 'Anomaly']['Volume'], color='red', label='Anomaly')
plt.title('Cryptocurrency Trading Volume with Anomalies')
plt.xlabel('Date')
plt.ylabel('Volume')
plt.legend()

# Plotting the residual component with anomalies highlighted
plt.subplot(2, 1, 2)
plt.plot(data['Residual'], label='Residual')
plt.scatter(data[data['Anomaly'] == 'Anomaly'].index, data[data['Anomaly'] == 'Anomaly']['Residual'], color='red', label='Anomaly')
plt.title('Residual Component with Anomalies')
plt.xlabel('Date')
plt.ylabel('Residual')
plt.legend()

plt.tight_layout()
plt.show()

print(data[data['Anomaly'] == 'Anomaly'])