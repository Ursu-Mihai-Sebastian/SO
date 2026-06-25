import requests
import json
from Utile.config import API_NINJA_KEY


class NutritionCalculator:
    def __init__(self):
        self.api_key = API_NINJA_KEY
        self.api_url = "https://api.api-ninjas.com/v1/nutrition"
        self.cache = {}

    def calculeaza_nutritie(self, lista_ingrediente):
        # 1. Cache
        lista_ingrediente.sort()
        semnatura = json.dumps(lista_ingrediente)
        if semnatura in self.cache:
            return self.cache[semnatura]

        # 2. API Call
        query = ", ".join(lista_ingrediente)
        headers = {'X-Api-Key': self.api_key}

        totaluri = {"grasimi": 0, "carbo": 0}

        try:
            r = requests.get(self.api_url, headers=headers, params={'query': query}, timeout=10)
            if r.status_code == 200:
                items = r.json()
                for item in items:
                    fat = item.get('fat_total_g')
                    if isinstance(fat, (int, float)): totaluri['grasimi'] += fat

                    carb = item.get('carbohydrates_total_g')
                    if isinstance(carb, (int, float)): totaluri['carbo'] += carb
        except Exception as e:
            print(f"Eroare Nutritie: {e}")

        rezultat = {
            "calorii": "Premium (Locked)",
            "proteine": "Premium (Locked)",
            "grasimi": round(totaluri['grasimi'], 1),
            "carbohidrati": round(totaluri['carbo'], 1)
        }

        self.cache[semnatura] = rezultat
        return rezultat