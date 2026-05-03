import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor

# Load dataset
df = pd.read_csv("data/data.csv")
df = df.dropna()

df["Station"] = df["From_Station"]
df["Crowd"] = df["Passengers"]

df["Date"] = pd.to_datetime(df["Date"])
df["Hour"] = df["Date"].dt.hour
df["Day"] = df["Date"].dt.day_name()

X = df[["Station", "Hour", "Day"]].copy()
y = df["Crowd"]

le_station = LabelEncoder()
le_day = LabelEncoder()

X["Station"] = le_station.fit_transform(X["Station"])
X["Day"] = le_day.fit_transform(X["Day"])

model = RandomForestRegressor(n_estimators=100)
model.fit(X, y)

print("✅ Model Ready")

station_base = {
    "Rajiv Chowk": 200000,
    "Kashmere Gate": 150000,
    "Hauz Khas": 120000,
    "Noida City Centre": 90000,
    "Botanical Garden": 90000,
    "Vaishali": 70000,
    "Anand Vihar": 110000,
    "Dwarka Sector 21": 80000
}

# 🔥 FIXED FUNCTION (DEFAULT VALUES ADDED)
def predict(station, hour, day, temp=30, rain="No", holiday="No"):

    if hour >= 23 or hour < 6:
        return {
            "crowd": 0,
            "rain": 0,
            "holiday": 0,
            "suggestion": "Metro Closed",
            "time_category": "Closed",
            "trend": []
        }

    base = station_base.get(station, 80000)

    # Time logic
    if 7 <= hour <= 10:
        time_factor = 1.4
    elif 17 <= hour <= 21:
        time_factor = 1.6
    elif 11 <= hour <= 16:
        time_factor = 1.1
    else:
        time_factor = 0.7

    # Day logic
    day_factor = 0.8 if day in ["Saturday", "Sunday"] else 1.2

    # Weather
    weather_factor = 1.0
    if temp > 35:
        weather_factor *= 0.9
    if rain == "Yes":
        weather_factor *= 1.1

    # Holiday
    holiday_factor = 0.7 if holiday == "Yes" else 1.1

    # ML adjustment
    try:
        s = le_station.transform([station])[0]
        d = le_day.transform([day])[0]

        input_df = pd.DataFrame([[s, hour, d]], columns=["Station", "Hour", "Day"])
        ml_pred = model.predict(input_df)[0]

        ml_factor = 0.8 + (ml_pred / (ml_pred + 50))
    except:
        ml_factor = 1.0

    final = base * time_factor * day_factor * weather_factor * holiday_factor * ml_factor

    crowd = int(final)

    return {
        "crowd": crowd,
        "rain": 1 if rain == "Yes" else 0,
        "holiday": 1 if holiday == "Yes" else 0,
        "suggestion": "Heavy rush — avoid" if crowd > 200000 else "Travel safe",
        "time_category": "Peak Hours" if crowd > 200000 else "Normal",
        "trend": [
            max(0, crowd - 50000),
            max(0, crowd - 20000),
            crowd,
            max(0, crowd - 30000)
        ]
    }