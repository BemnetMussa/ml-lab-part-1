import numpy as np
from sklearn.linear_model import LogisticRegression
features = np.array([[0.1, 0.3], [0.4, 0.6], [0.5, 0.2], [0.6, 0.9]])
labels = np.array([0, 0, 1, 1])  # 0 = not spam, 1 = spam
model = LogisticRegression()
model.fit(features, labels)
new_email_features = np.array([[0.4, 0.7]])
prediction = model.predict(new_email_features)
print(f"The email is {'spam' if prediction[0] == 1 else 'not spam'} based on features {new_email_features[0]}.")
