from tkinter import messagebox

class ErrorHandler:
    def show_error(self, message):
        messagebox.showerror("Eroare", message)
