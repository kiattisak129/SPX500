import numpy as np
from sklearn import linear_model
from sklearn.model_selection import train_test_split
import pandas as pd
import joblib

# Load Data
data = pd.read_csv('spx.csv')

# แปลงคอลัมน์ date เป็น datetime
data['date'] = pd.to_datetime(data['date'], format="%d-%b-%y")

# สร้างฟีเจอร์จากวันที่
data['year'] = data['date'].dt.year
data['month'] = data['date'].dt.month
data['day'] = data['date'].dt.day

# ฟีเจอร์ X ใช้ข้อมูลเวลา
x = data[['year', 'month', 'day']]
y = data['close']

# ลบ missing values
data_clean = pd.concat([x, y], axis=1).dropna()
x = data_clean.iloc[:, :-1]
y = data_clean.iloc[:, -1]

# แปลง y เป็น 1D array
y = np.array(y).ravel()

# ตรวจสอบ missing values
assert not x.isnull().any().any(), "Missing values in x"
assert not np.isnan(y).any(), "Missing values in y"

# Train/Test Split
x_train, x_test, y_train, y_test = train_test_split(
    x, y, test_size=0.3, random_state=0
)

# Build Model
net = linear_model.LinearRegression()
net.fit(x_train, y_train)

# Test Model
y_pred = net.predict(x_test)

# Evaluate Model
mape = np.mean(np.abs((y_test - y_pred) / y_test) * 100)
print('MAPE :', np.round(mape, 2))

# Export Model
joblib.dump(net, "spx-model.pkl")
