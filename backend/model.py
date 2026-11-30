import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
#from sklearn.linear_model import LinearRegression
#from sklearn.neighbors import KNeighborsRegressor
#from sklearn.tree import DecisionTreeRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

def train_model():
    data = pd.read_excel('data/data_2024-06-13_2025-06-13.xlsx') # Ucitavanje Excel file-a
    data = data.dropna() # Brisanje null vrijednosti (iskljucivo kao dodatna provjera)

    X = data.drop(columns=['uvindex']) # Relevatni parametri, koriste se sve kolone iz Excel file-a izuzev ciljne
    y = data['uvindex'] # Ciljna varijabla - prediktuje se UV indeks

    categorical_columns = X.select_dtypes(include=['object', 'category']).columns # Na pocetku su bile prisutne i kategorijske varijable
                                                                                  # te ih je bilo potrebno razdvojiti zbog enkodiranja          
    numeric_columns = X.select_dtypes(exclude=['object', 'category']).columns # Numericke kolone zadrzavamo, dakle sve osim kategorijskih

    
    if len(categorical_columns) > 0: # Da se ne bi javio problem kada obrisemo odredjene kolone, prvo provjeravamo da li ih uopste ima
        X_encoded = pd.get_dummies(X[categorical_columns], drop_first=True) # Ukoliko postoje enkodiramo kategorijske kolone
    else:
        X_encoded = pd.DataFrame(index=X.index)  # Prazan DataFrame koji ima iste indekse kao X, sluzi samo da se ne rusi program

    X_final = pd.concat([X[numeric_columns], X_encoded], axis=1) # Nakon enkodiranja potrebno ih je u takvom formatu pridruziti numerickim


    X_train, X_test, y_train, y_test = train_test_split(X_final, y, test_size=0.2, random_state=42) # Dijelimo podatke na trening i test
                                                                                                    # set, 80 - 20

    model = RandomForestRegressor(n_estimators=200, random_state=42) # Primjenjujemo Random Forest Regressor

    # ---- Testiranje modela na drugim algoritmima: ----
        #model = LinearRegression()
        #model = KNeighborsRegressor(n_neighbors=5)
        #model = DecisionTreeRegressor(random_state=42)
    
    model.fit(X_train, y_train) # Treniramo model 
    y_pred = model.predict(X_test) # Testiramo model 

    # ---- Koristenje metrika za mjerenje kvalitete modela - regresija: ----
    mae = mean_absolute_error(y_test, y_pred) # srednja apsolutna greska
    rmse = np.sqrt(mean_squared_error(y_test, y_pred)) # korijen srednje kvadratne greske
    r2 = r2_score(y_test, y_pred) # r na kvadrat

    # ---- Ispis evaluacije - metrike: ----
    print("----- EVALUACIJA MODELA -----")
    print(f"MAE: {mae:.2f}")
    print(f"RMSE: {rmse:.2f}")
    print(f"R² Score: {r2:.2f}")
    print("-----------------------------")

    joblib.dump(model, 'backend/model/random_forest_model.pkl') # Sacuvamo trenirani model
    joblib.dump(X_final.columns, 'backend/model/model_columns.pkl') # Sacuvamo koristene kolone
    print("Model i korištene kolone su sačuvani.")
