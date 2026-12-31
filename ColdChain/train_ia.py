# Entraînement : prédire la température 15 min à l'avance (régression linéaire)
import json, sys
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

d = pd.read_excel(sys.argv[1])
for c in ["Temperature", "Humidity"]:
    # les cellules transformées en dates par Excel sont ignorées puis interpolées
    d[c] = pd.to_numeric(d[c].astype(str), errors="coerce").interpolate().bfill()
for k in [5, 10, 15]:
    d[f"T{k}"] = d.Temperature.shift(k)
d["cible"] = d.Temperature.shift(-15)
d = d.dropna(subset=["T15", "cible"])
cols = ["Temperature", "Humidity", "T5", "T10", "T15"]
n = int(len(d) * 0.8)
train, test = d.iloc[:n - 15], d.iloc[n:]
m = LinearRegression().fit(train[cols], train.cible)
print("MAE reference :", round(mean_absolute_error(test.cible, test.Temperature), 3))
print("MAE modele    :", round(mean_absolute_error(test.cible, m.predict(test[cols])), 3))
json.dump({"coef": m.coef_.tolist(), "intercept": float(m.intercept_)}, open("DHT/modele_ia.json", "w"))
