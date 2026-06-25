import tkinter as tk
from tkinter import ttk, messagebox
import threading
import requests
from io import BytesIO
from PIL import Image, ImageTk
from deep_translator import GoogleTranslator
from Core_proiect.rm import RecipeManager
from Core_proiect.nc import NutritionCalculator


class RecipeDetailsWindow:
    def __init__(self, master, reteta, limba="English"):
        self.master = master
        self.reteta = reteta
        self.limba_tinta = "ro" if limba == "Romana" else "en"

        self.db_manager = RecipeManager()
        self.nutrition_calc = NutritionCalculator()

        # Verificam daca este deja salvata la pornire
        self.e_favorita = self.db_manager.este_favorita(self.reteta['id'])

        self.win = tk.Toplevel(master)
        self.win.title(f"Detalii: {reteta['titlu']}")
        self.win.geometry("700x850")
        self.win.configure(bg="white")

        self.creaza_ui()

        threading.Thread(target=self.incarca_imagine_thread, daemon=True).start()
        threading.Thread(target=self.obtine_nutritie_thread, daemon=True).start()

        if self.limba_tinta == "ro":
            threading.Thread(target=self.traduce_continut_thread, daemon=True).start()

    def creaza_ui(self):
        # Header
        header_frame = tk.Frame(self.win, bg="white", pady=10, padx=20)
        header_frame.pack(fill=tk.X)

        self.lbl_title = tk.Label(header_frame, text=self.reteta['titlu'],
                                  font=("Georgia", 18, "bold"), bg="white", wraplength=400, justify="left")
        self.lbl_title.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 1. Determinam textul si culoarea initiala
        if self.e_favorita:
            txt_btn = "Elimina"
            bg_btn = "#757575"
        else:
            txt_btn = "Salveaza"
            bg_btn = "#e91e63"

        # 2. Cream butonul dinamic
        self.btn_actiune = tk.Button(header_frame, text=txt_btn, bg=bg_btn, fg="white",
                                     font=("Arial", 10, "bold"), padx=15, pady=5, relief="flat",
                                     command=self.gestioneaza_favorite)
        self.btn_actiune.pack(side=tk.RIGHT)


        # Scroll area
        container = tk.Frame(self.win, bg="white")
        container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(container, bg="white")
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)

        self.content = tk.Frame(self.canvas, bg="white", padx=20, pady=10)

        self.window_id = self.canvas.create_window((0, 0), window=self.content, anchor="nw")

        self.content.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Scroll Local
        self.win.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)

        # 1. Imagine
        self.img_label = tk.Label(self.content, text="Se incarca imaginea...", bg="#f0f0f0", height=10)
        self.img_label.pack(fill=tk.X, pady=(0, 15))

        # 2. Nutritie
        self.frame_nutritie = tk.Frame(self.content, bg="#e3f2fd", padx=15, pady=15, bd=1, relief="solid")
        self.frame_nutritie.pack(fill=tk.X, pady=(0, 20))

        tk.Label(self.frame_nutritie, text="Valori Nutritive / Nutrition", font=("Arial", 11, "bold"),
                 bg="#e3f2fd").pack(anchor="w")
        self.lbl_nutritie_rez = tk.Label(self.frame_nutritie, text="Se calculeaza...", bg="#e3f2fd",
                                         font=("Consolas", 10))
        self.lbl_nutritie_rez.pack(anchor="w")

        # 3. Ingrediente
        self.lbl_ing_header = tk.Label(self.content, text="Ingrediente:", font=("Arial", 14, "bold"), bg="white",
                                       fg="#4CAF50")
        self.lbl_ing_header.pack(anchor="w", pady=(10, 5))

        self.ing_labels = []
        for ing in self.reteta['ingrediente']:
            l = tk.Label(self.content, text=f"• {ing}", bg="white", font=("Arial", 11), wraplength=600, justify="left")
            l.pack(anchor="w")
            self.ing_labels.append(l)

        # 4. Instructiuni
        self.lbl_instr_header = tk.Label(self.content, text="Instructiuni:", font=("Arial", 14, "bold"), bg="white",
                                         fg="#4CAF50")
        self.lbl_instr_header.pack(anchor="w", pady=(25, 5))

        instr = self.reteta.get('instructiuni', '...')
        self.lbl_instr_text = tk.Label(self.content, text=instr, bg="white", font=("Arial", 11), wraplength=620,
                                       justify="left")
        self.lbl_instr_text.pack(anchor="w", pady=(0, 20))

    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.window_id, width=event.width)

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except:
            pass

    def incarca_imagine_thread(self):
        img_url = self.reteta.get('imagine', '')
        if not img_url:
            self.img_label.config(text="Fara imagine", height=2)
            return

        try:
            response = requests.get(img_url, timeout=5)
            img_data = response.content

            pil_img = Image.open(BytesIO(img_data))

            # Dimensiunea imaginii
            target_width = 660
            w_percent = (target_width / float(pil_img.size[0]))
            h_size = int((float(pil_img.size[1]) * float(w_percent)))

            pil_img = pil_img.resize((target_width, h_size), Image.Resampling.LANCZOS)

            self.photo = ImageTk.PhotoImage(pil_img)
            self.win.after(0, lambda: self.img_label.config(image=self.photo, text="", height=0))

        except Exception as e:
            print(f"Eroare imagine: {e}")
            self.win.after(0, lambda: self.img_label.config(text="Eroare imagine", height=2))

    def traduce_continut_thread(self):
        try:
            translator = GoogleTranslator(source='auto', target='ro')

            titlu_ro = translator.translate(self.reteta['titlu'])
            self.lbl_title.config(text=titlu_ro)

            instr_ro = translator.translate(self.reteta.get('instructiuni', ''))
            self.lbl_instr_text.config(text=instr_ro)

            text_ingrediente = "\n".join(self.reteta['ingrediente'])
            text_ingrediente_ro = translator.translate(text_ingrediente)
            lista_ro = text_ingrediente_ro.split('\n')

            for i, label in enumerate(self.ing_labels):
                if i < len(lista_ro):
                    label.config(text=f"• {lista_ro[i]}")

            self.lbl_ing_header.config(text="Ingrediente:")
            self.lbl_instr_header.config(text="Mod de preparare:")

        except Exception as e:
            print(f"Eroare traducere: {e}")

    def obtine_nutritie_thread(self):
        try:
            valori = self.nutrition_calc.calculeaza_nutritie(self.reteta['ingrediente'])
            text = (f"Grasimi: {valori['grasimi']}g | Carbo: {valori['carbohidrati']}g\n"
                    f"Calorii: {valori['calorii']} | Proteine: {valori['proteine']}")
            self.win.after(0, lambda: self.lbl_nutritie_rez.config(text=text))
        except:
            pass

    # --- AM ADAUGAT FUNCTIA ASTA (Si am sters-o pe cea veche 'salveaza_la_favorite') ---
    def gestioneaza_favorite(self):
        if self.e_favorita:
            # CAZUL 1: E deja favorita -> Vrea sa o STEARGA
            succes, mesaj = self.db_manager.sterge_reteta(self.reteta['id'])
            if succes:
                self.e_favorita = False  # Tinem minte ca nu mai e favorita
                # Transformam butonul inapoi in "Salveaza"
                self.btn_actiune.config(text="Salveaza", bg="#e91e63")
                messagebox.showinfo("Succes", "Reteta a fost eliminata din favorite.")
            else:
                messagebox.showerror("Eroare", mesaj)

        else:
            # CAZUL 2: Nu e favorita -> Vrea sa o SALVEZE
            succes, mesaj = self.db_manager.salveaza_reteta_favorita(self.reteta)
            if succes:
                self.e_favorita = True  # Tinem minte ca acum e favorita
                # Transformam butonul in "Elimina"
                self.btn_actiune.config(text="Elimina", bg="#757575")
                messagebox.showinfo("Succes", mesaj)
            else:
                messagebox.showerror("Eroare", mesaj)