from flask import Flask, request, jsonify
import pandas as pd
import joblib
import requests
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

API_KEY = '' # API kljuc za stranicu Visual Crossing
BASE_URL = 'https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline' # Visual Crossing URL

model = joblib.load('backend/model/random_forest_model.pkl') # Ucitavanje modela 
model_columns = joblib.load('backend/model/model_columns.pkl') # Ucitavanje kolona koristenih pri treniranju

def fetch_uv_index_from_api(city, date): # Funkcija koja dohvata UV indeks za odredjeni grad i dan
    url = f"{BASE_URL}/{city}/{date}" # Formiranje API poziva
    params = { # Parametri za API: metricke jedinice, API kljuc, dnevni podaci
        'unitGroup': 'metric',
        'key': API_KEY,
        'include': 'days',
    }
    response = requests.get(url, params=params) # Get zahtjev prema URL koji je formiran iznad
    if response.status_code == 200: # Provjera da li je uspjesan odgovor
        data = response.json() # Pretvaranje JSON odgovora
        if 'days' in data and len(data['days']) > 0: # Provjera da li u podacima iznad postoji sekcija sa dnevnim podacima 
            return data['days'][0].get('uvindex', None) # Ukoliko postoji taj dan, vraca UV indeks
        else:
            raise ValueError(f"UV indeks nije dostupan za grad {city} na dan {date}.") # Ako nema podataka za taj dan ispisuje gresku
    else:
        raise ValueError(f"Fetch podataka nije uspješan. Status: {response.status_code}, Poruka: {response.text}") # Ako API odgovor 
                                                                                                        # nije uspjesan ispisuje gresku

def get_recommendation(uv_index): # Funkcija za preporuke na osnovu vrijednosti UV indeksa (pocetni ispis)
    if uv_index <= 2:
        return "Nisu potrebne zaštitne mjere."
    elif 3 <= uv_index <= 7:
        return "Sredinom dana potražite hlad."
    elif uv_index >= 8:
        return "Izbjegavajte boravak na otvorenom."
    return "Nevalidan UV indeks." # Ispis greske

@app.route('/predict', methods=['POST']) # POST endpoint /predict
def predict(): # Funkcija koja se pokrece kada stigne zahtjev na /predict
    try:
        data = request.get_json() # JSON podaci iz zahtjeva se spasavaju u varijablu data
        city = data.get('city') # Iz te varijable se izdvaja ime grada (koji je korisnik odabrao)
        days = int(data.get('days')) # Kao i broj dana za predikciju (koje je korisnik odabrao)

        full_data = pd.read_excel('data/data_2024-06-13_2025-06-13.xlsx') # Ucitavaju se svi podaci iz Excel-a
        city_data = full_data[full_data['name'] == city].copy() # U posebnu varijablu se kopiraju podaci samo za odabrani grad

        predictions = [] # Inicijalizacija liste predikcija

        for day in range(days): # Kod ispod je za svaki dan koji je odabran
            recent_data = city_data.iloc[-(day + 1)].drop(labels='uvindex') # Stvarni UV indeks se spasava u zasebnu varijablu
            df = pd.DataFrame([recent_data]) # Jedan red podataka se pretvara u DataFrame

            categorical_columns = df.select_dtypes(include=['object', 'category']).columns # Odvajanje kategorijskih varijabli 
                                                                                           # zbog enkodiranja
            numeric_columns = df.select_dtypes(exclude=['object', 'category']).columns # Odvajanje numeričkih varijabli
            df_encoded = pd.get_dummies(df[categorical_columns], drop_first=True) # Enkodiranje kategorijskih varijabli
            df_final = pd.concat([df[numeric_columns], df_encoded], axis=1) # Ponovno spajanje kategorijskih varijabli sa numerickim

            missing_columns = [col for col in model_columns if col not in df_final.columns] # Provjera koje kolone nedostaju 
                                                                                            # u odnosu na trenirani model
            missing_df = pd.DataFrame(0, index=df_final.index, columns=missing_columns) # Sve nedostajuce popunjava nulama 
            df_final = pd.concat([df_final, missing_df], axis=1) # Nedostajuce kolone se dodaju u ulazne podatke
            df_final = df_final[model_columns] # Kolone idu istim redom sad kao i kad se model trenirao

            predicted_uv = model.predict(df_final)[0] # Prediktovani UV indeks se spasava u zasebnu varijablu
            date_str = (pd.Timestamp.today() + pd.Timedelta(days=day)).strftime('%Y-%m-%d') # Formatiranje datuma zbog ispisa
            actual_uv = fetch_uv_index_from_api(city, date_str) # Stvarni UV indeks se spasava u zasebnu varijablu
            difference = abs(predicted_uv - actual_uv) # Izracunavanje razlike tj. greske (stvarni i prediktovani UV)
            recommendation = get_recommendation(actual_uv) # Na osnovu stvarnog UV indeksa se daje preporuka korisniku
            predictions.append({ # U listu se dodaju rezultati i preporuke
                'day': int(day + 1),
                'predicted_uv': float(predicted_uv),
                'actual_uv': float(actual_uv),
                'difference': float(difference),
                'recommendation': recommendation
            })

        return jsonify(predictions), 200 # Vracaju se predikcije u JSON formatu

    except Exception as e: 
        return jsonify({'error': str(e)}), 500 # Vraca se poruka greske
    

if __name__ == "__main__":
    app.run(debug=True) # Pokretanje



