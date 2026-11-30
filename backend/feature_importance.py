import joblib
import pandas as pd

model = joblib.load('backend/model/random_forest_model.pkl')
model_columns = joblib.load('backend/model/model_columns.pkl')

importances = model.feature_importances_ # spomenuto na vježbama

# priprema za ispis u postotcima - poredano (koliko % neka varijabla ima uticaj na drugu)
importance_df = pd.DataFrame({
    'Feature': model_columns,
    'Importance (%)': (importances / importances.sum()) * 100
}).sort_values(by='Importance (%)', ascending=False)

# Ispis
print("---- korelacija varijabli ----")
print(importance_df.to_string(index=False))
