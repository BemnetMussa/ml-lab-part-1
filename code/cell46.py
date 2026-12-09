import pandas as pd
from sklearn.linear_model import LinearRegression
data = pd.read_csv("house-prices.csv")
X = data[["SqFt", "Bedrooms"]]
y = data["Price"]
model = LinearRegression()
model.fit(X, y)
new_house = [[5, 3]]
predicted_price = model.predict(new_house)[0]
print("Predicted Price:", predicted_price)
