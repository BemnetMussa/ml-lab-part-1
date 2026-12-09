import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
sizes = np.array([50, 60, 70, 80, 100])
prices = np.array([150000, 180000, 210000, 240000, 300000])
sizes = sizes.reshape(-1, 1)
model = LinearRegression()
model.fit(sizes, prices)
new_size = np.array([[85]])
predicted_price = model.predict(new_size)
print(f"Predicted price for a house of {new_size[0][0]} sqm is ${predicted_price[0]:,.2f}")
plt.scatter(sizes, prices, color='blue', label='Actual prices')
plt.plot(sizes, model.predict(sizes), color='red', label='Regression Line')
plt.scatter(new_size, predicted_price, color='green', label='Prediction')
plt.xlabel('Size (sqm)')
plt.ylabel('Price ($)')
plt.title('House Price Prediction')
plt.legend()
plt.show()
