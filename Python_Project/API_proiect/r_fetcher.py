import requests
from deep_translator import GoogleTranslator
from Core_proiect.ai_classifier import RecipeIntentClassifier


class RecipeFetcher:
    def __init__(self):
        self.url_baza_themealdb = "https://www.themealdb.com/api/json/v1/1/"
        self.ai_classifier = RecipeIntentClassifier()

    def fetch_recipes(self, ingrediente, sursa="themealdb"):
        if sursa == "themealdb":
            return self.cauta_themealdb(ingrediente)
        return []

    def cauta_themealdb(self, ingrediente_raw):
        try:
            # 1. Cream contextul: "ingrediente pentru: "
            # Asta forteaza Google sa detecteze limba romana si Contextul culinar.
            input_cu_context = f"ingrediente pentru: {ingrediente_raw}"

            # 2. Traducem toata propozitia
            traducere_context = GoogleTranslator(source='auto', target='en').translate(input_cu_context)
            print(f"Traducere Smart: '{input_cu_context}' = '{traducere_context}'")

            # 3. Curatam contextul din engleza ("ingredients for:")
            # Stergem prefixul ca sa ramanem doar cu mancarea
            text_curat = traducere_context.lower().replace("ingredients for:", "").replace("ingredients for",
                                                                                           "").strip()

            # Daca traducerea a esuat, folosim originalul
            if not text_curat:
                text_curat = ingrediente_raw

        except Exception as e:
            print(f"Eroare traducere: {e}")
            text_curat = ingrediente_raw


        # 1. AI predictie intentie
        intentie_user = self.ai_classifier.prezice_categorie(text_curat)
        print(f"AI Predictie: {intentie_user}")

        # 2. Pregatim lista pentru API
        # inlocuim 'and' pentru ca uneori Google traduce "pui, vita" in "chicken and beef"
        lista_ingrediente = [
            ing.strip()
            for ing in text_curat.replace(',', ' ').replace(' and ', ' ').split()
            if ing.strip()
        ]

        print(f"Cautam in API: {lista_ingrediente}")

        # 3. Cautare
        if len(lista_ingrediente) == 1:
            rezultate = self.cauta_ingredient(lista_ingrediente[0])
        else:
            rezultate = self.cauta_ingrediente(lista_ingrediente)

        # 4. Sortare
        if intentie_user and rezultate:
            rezultate.sort(key=lambda x: (
                0 if x.get('categorie') == intentie_user else 1,
                -x.get('scor_potrivire', 0)
            ))

        return rezultate[:12]

    def cauta_ingredient(self, ingredient):
        url = f"{self.url_baza_themealdb}filter.php"
        try:
            r = requests.get(url, params={'i': ingredient.lower()}, timeout=10)
            data = r.json()
            retete = data.get('meals') or []

            rezultate = []
            for reteta in retete[:8]:
                detalii = self.obtine_detalii_reteta(reteta['idMeal'])
                if detalii:
                    rezultate.append(self.formateaza_reteta(detalii))
            return rezultate
        except Exception as e:
            print(f"Err API: {e}")
            return []

    def cauta_ingrediente(self, lista_ingrediente):
        toate_retetele = {}
        for ing in lista_ingrediente:
            retete = self.cauta_ingredient(ing)
            for r in retete:
                rid = r['id']
                if rid not in toate_retetele:
                    r['ingrediente_potrivite'] = set()
                    toate_retetele[rid] = r
                toate_retetele[rid]['ingrediente_potrivite'].add(ing)

        final = []
        for r in toate_retetele.values():
            potriviri = len(r['ingrediente_potrivite'])
            r['scor_potrivire'] = round((potriviri / len(lista_ingrediente)) * 100, 1)
            r['ingrediente_potrivite'] = list(r['ingrediente_potrivite'])
            final.append(r)

        final.sort(key=lambda x: x['scor_potrivire'], reverse=True)
        return final

    def obtine_detalii_reteta(self, id_reteta):
        try:
            url = f"{self.url_baza_themealdb}lookup.php"
            r = requests.get(url, params={'i': id_reteta}, timeout=5)
            return r.json().get('meals')[0]
        except:
            return None

    def formateaza_reteta(self, d):
        ingrediente = []
        for i in range(1, 21):
            ing = d.get(f'strIngredient{i}')
            mes = d.get(f'strMeasure{i}')
            if ing and ing.strip():
                ingrediente.append(f"{mes or ''} {ing}".strip())

        return {
            'id': d['idMeal'],
            'titlu': d['strMeal'],
            'categorie': d['strCategory'],
            'instructiuni': d['strInstructions'],
            'imagine': d['strMealThumb'],
            'ingrediente': ingrediente,
            'scor_potrivire': 100
        }