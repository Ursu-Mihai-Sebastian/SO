from UI_proiect.ss import SearchScreen
import tkinter as tk

def main():

    # Cream fereastra goala de baza
    root = tk.Tk()
    root.title("Smart Recipe Finder")
    root.geometry("800x600")

    # Instantiem clasa searchscreen (UI)
    SearchScreen(root)

    # Tinem aplicatia running
    root.mainloop()



main()