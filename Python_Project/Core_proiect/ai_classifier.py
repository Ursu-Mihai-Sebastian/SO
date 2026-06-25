from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline


class RecipeIntentClassifier:
    def __init__(self):
        self.model = None
        self.antreneaza_model()

    def antreneaza_model(self):
        # Model simplu  sa ghiceasca categoriabazat pe ingrediente.
        # 1. Dataset mic de antrenare (Ingrediente , Categorie)
        date_antrenare = [

            # Dessert
            ("sugar flour butter eggs vanilla chocolate", "Dessert"),
            ("sugar milk cocoa strawberry cream", "Dessert"),
            ("flour baking powder sugar fruits", "Dessert"),
            ("honey oats yogurt cinnamon", "Dessert"),
            ("chocolate cake sweet", "Dessert"),
            ("cheesecake mascarpone sugar biscuits", "Dessert"),
            ("pudding milk sugar vanilla", "Dessert"),

            # Main Course

            # 1. Pui si Porc
            ("chicken rice garlic onion salt pepper", "Chicken"),
            ("chicken breast eggs flour oil fry breadcrumbs", "Chicken"),
            ("chicken curry coconut milk spice", "Chicken"),
            ("pork grill steak sauce", "Pork"),

            # 2. Vita
            ("beef potato potatoes carrot onion oil meat", "Beef"),
            ("beef steak pepper salt garlic butter", "Beef"),
            ("beef burger onion cheese bread", "Beef"),
            ("stew beef potato carrot water tomato", "Beef"),
            ("beef stroganoff cream mushrooms onion", "Beef"),

            # 4. Peste
            ("fish lemon butter salt", "Seafood"),
            ("salmon cream dill lemon", "Seafood"),

            # Mic dejun si Diverse
            ("egg toast bacon cheese", "Breakfast"),
            ("omelet eggs cheese ham spinach", "Breakfast"),
            ("lettuce tomato cucumber oil vinegar", "Side"),
            ("potato fries salt ketchup", "Side"),
            ("mashed potato milk butter salt", "Side")
        ]

        # Separam datele (X = text, y = eticheta)
        X_train = [x[0] for x in date_antrenare]
        y_train = [x[1] for x in date_antrenare]

        # 2. Cream un Pipeline:
        # CountVectorizer transforma textul in numere (matrice)
        # MultinomialNB este algoritmul care invata probabilitatile
        self.model = make_pipeline(CountVectorizer(), MultinomialNB())

        # 3. Antrenam modelul
        self.model.fit(X_train, y_train)
        # print("Model AI antrenat!")

    def prezice_categorie(self, text_ingrediente):
        """
        Primeste: 'zahar, faina'
        Returneaza: 'Dessert'
        """
        # Verificam daca a fost antrenat
        if not self.model:
            return None

        preditie = self.model.predict([text_ingrediente])[0]

        # Calculam cat de sigur este modelul
        probabilitati = self.model.predict_proba([text_ingrediente])[0]
        incredere = max(probabilitati)

        # Daca AI-ul nu e sigur (sub 40%), returnam None (lasam sortarea normala)
        if incredere < 0.4:
            return None

        return preditie