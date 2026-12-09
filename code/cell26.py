import pandas
from sklearn import linear_model
df = pandas.read_csv("data.csv")
X = df[['Weight', 'Volume']]
y = df['CO2']
regr = linear_model.LinearRegression()
regr.fit(X, y)
# Predict CO2 emission for weight=2300 kg, volume=1300 cm3
predictedCO2 = regr.predict([[2300, 1300]])
print(predictedCO2)
