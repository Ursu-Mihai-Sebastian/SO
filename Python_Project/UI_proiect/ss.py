import tkinter as tk
from tkinter import ttk
from Core_proiect.rm import RecipeManager
from API_proiect.r_fetcher import RecipeFetcher
from Core_proiect.nc import NutritionCalculator
from UI_proiect.rd import RecipeDetailsWindow
from Utile.errors import ErrorHandler
import threading

class SearchScreen:

    def __init__(self, master):
        #Primim fereastra de baza din main
        self.master = master

        self.manager_retete = RecipeManager()
        self.cautator_retete = RecipeFetcher()
        self.calculator_nutritie = NutritionCalculator()
        self.eroare_handler = ErrorHandler()

        self.style_ui()
        self.creaza_interfata()

    def style_ui(self):
        self.bg_color = "#f0f2f5"
        self.primary_color = "#4CAF50"
        self.secondary_color = "#FF9800"
        self.master.configure(bg=self.bg_color)

    def creaza_interfata(self):

        # Header
        header_frame = tk.Frame(self.master, bg=self.bg_color, pady=10)
        header_frame.pack(fill=tk.X)

        tk.Label(header_frame, text="Smart Recipe Finder", font=("Helvetica", 18, "bold"), bg=self.bg_color).pack()

        # Selector Limba
        lang_frame = tk.Frame(header_frame, bg=self.bg_color)
        lang_frame.pack(pady=5)
        tk.Label(lang_frame, text="Afisare detalii in:", bg=self.bg_color).pack(side=tk.LEFT)
        self.combo_limba = ttk.Combobox(lang_frame, values=["English", "Romana"], state="readonly", width=10)
        self.combo_limba.current(0)
        self.combo_limba.pack(side=tk.LEFT, padx=5)

        tk.Label(header_frame, text="Ce ingrediente ai astazi?", font=("Arial", 10), bg=self.bg_color, fg="#666").pack(
            pady=(5, 10))

        input_frame = tk.Frame(header_frame, bg=self.bg_color)
        input_frame.pack()

        self.camp_intrare = tk.Entry(input_frame, width=30, font=("Arial", 12))
        self.camp_intrare.pack(side=tk.LEFT, padx=5)
        self.camp_intrare.bind('<Return>', lambda event: self.start_cautare())

        btn_cauta = tk.Button(input_frame, text="Cauta", bg=self.primary_color, fg="white",
                              font=("Arial", 10, "bold"), padx=10, pady=2, relief="flat", command=self.start_cautare)
        btn_cauta.pack(side=tk.LEFT, padx=2)

        btn_fav = tk.Button(input_frame, text="⭐ Favorite", bg=self.secondary_color, fg="white",
                            font=("Arial", 10, "bold"), padx=10, pady=2, relief="flat", command=self.arata_favorite)
        btn_fav.pack(side=tk.LEFT, padx=2)

        # Zona rezultate
        container_rezultate = tk.Frame(self.master, bg=self.bg_color)
        container_rezultate.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(container_rezultate, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container_rezultate, orient="vertical", command=self.canvas.yview)

        self.lista_frame = tk.Frame(self.canvas, bg=self.bg_color)

        self.window_id = self.canvas.create_window((0, 0), window=self.lista_frame, anchor="nw")

        self.lista_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Scroll Global
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    # Ca sa poti da scroll dupa adaugarea retelor
    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    # Design responsiv la marirea ferestrei
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.window_id, width=event.width)

    # Ca scrollul global sa nu afecteze toate ferestrele, identifica ca se afla intr-un pop up
    def _on_mousewheel(self, event):

        try:
            widget_name = str(event.widget)
            if "!toplevel" in widget_name:
                return  #

            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except:
            pass

    def start_cautare(self):
        ingrediente = self.camp_intrare.get().strip()
        if not ingrediente: return

        self.curata_lista()

        # 1. Cream loader-ul si il salvam in 'self' ca sa il putem sterge din alta functie
        self.loader = tk.Label(self.lista_frame, text="Se proceseaza...",
                                bg=self.bg_color, font=("Arial", 12, "italic"))
        self.loader.pack(pady=20)

        # 2. Pornim un Thread
        # Thread-ul va rula functia 'run_cautare_background' fara sa blocheze fereastra
        threading.Thread(target=self.run_cautare_background, args=(ingrediente,), daemon=True).start()

    def run_cautare_background(self, ingrediente):
        try:
            retete = self.cautator_retete.fetch_recipes(ingrediente, "themealdb")

            # 3. Cand e gata, folosim 'after' pentru a programa afisarea inapoi pe Thread-ul Principal
            self.master.after(0, lambda: self.finalizeaza_cautarea(retete))

        except Exception as e:
            self.master.after(0, lambda: self.afiseaza_eroare(str(e)))

    def finalizeaza_cautarea(self, retete):
        if hasattr(self, 'loader'):
            self.loader.destroy()  # Stergem textul "Se proceseaza..."
        self.afiseaza_lista_retete(retete)

    def afiseaza_eroare(self, mesaj):
        # 1. Stergem Se proceseaza
        if hasattr(self, 'loader'):
            self.loader.destroy()

        # 2. Costruim mesaj eroare
        text_complet = f"A aparut o problema la cautare.\n\nDetalii tehnice: {mesaj}"
        self.eroare_handler.show_error(text_complet)

    def arata_favorite(self):
        self.curata_lista()
        retete_db = self.manager_retete.get_favorite()
        if not retete_db:
            tk.Label(self.lista_frame, text="Nu ai retete salvate.", bg=self.bg_color).pack(pady=20)
            return

        lista_ui = []
        for r in retete_db:
            lista_ui.append({
                'id': r['id_themealdb'],
                'titlu': r['titlu'],
                'categorie': 'Salvat',
                'ingrediente': [],
                'scor_potrivire': 100
            })

        tk.Label(self.lista_frame, text=f"⭐ Retetele tale favorite:",
                 bg=self.bg_color, font=("Arial", 10, "bold")).pack(pady=(0, 10), anchor="w")
        for reteta in lista_ui:
            self.creaza_card(reteta)

    def curata_lista(self):
        for widget in self.lista_frame.winfo_children():
            widget.destroy()

    def afiseaza_lista_retete(self, retete):
        if not retete:
            tk.Label(self.lista_frame, text="Nu s-au gasit retete.", bg=self.bg_color, fg="red").pack(pady=20)
            return
        for reteta in retete:
            self.creaza_card(reteta)

    def creaza_card(self, reteta):
        # 1. Rama cardului
        card = tk.Frame(self.lista_frame, bg="white", bd=1, relief="solid")
        card.pack(fill=tk.X, pady=5, padx=5, ipadx=10, ipady=5)

        # 2. Textul (Titlu si Categorie)
        tk.Label(card, text=reteta['titlu'], font=("Arial", 12, "bold"), bg="white").pack(anchor="w")
        detalii = f"{reteta.get('categorie', 'General')}"
        tk.Label(card, text=detalii, fg="gray", bg="white", font=("Arial", 9)).pack(anchor="w")

        # 3. Butonul "Vezi Detalii"
        btn = tk.Button(card, text="Vezi detalii", bg="#2196F3", fg="white", relief="flat",
                        command=lambda r=reteta: self.deschide_detalii(r))
        btn.pack(anchor="e", pady=(5, 0))


    def deschide_detalii(self, reteta):
        limba_selectata = self.combo_limba.get()
        if not reteta.get('ingrediente') or len(reteta['ingrediente']) == 0:
            self.master.config(cursor="wait")
            self.master.update()
            detalii_full = self.cautator_retete.obtine_detalii_reteta(reteta['id'])
            self.master.config(cursor="")
            if detalii_full:
                reteta_completa = self.cautator_retete.formateaza_reteta(detalii_full)
                RecipeDetailsWindow(self.master, reteta_completa, limba=limba_selectata)
        else:
            RecipeDetailsWindow(self.master, reteta, limba=limba_selectata)