from BD_proiect.db_connect import DatabaseConnection
from mysql.connector import Error


class RecipeManager:
    def __init__(self):
        pass

    def salveaza_reteta_favorita(self, reteta):
        #Primeste un dictionar cu datele retetei si salveaza ID-ul si Titlul in MySQL.
        conn = DatabaseConnection.get_connection()
        if conn is None:
            return False, "Nu s-a putut conecta la baza de date."

        try:
            cursor = conn.cursor()

            # 1. Verificam daca exista deja
            check_query = "SELECT id FROM retete_favorite WHERE id_themealdb = %s"
            cursor.execute(check_query, (reteta['id'],))
            if cursor.fetchone():
                return False, "Reteta este deja la favorite!"

            # 2. Inseram reteta
            insert_query = "INSERT INTO retete_favorite (id_themealdb, titlu) VALUES (%s, %s)"
            cursor.execute(insert_query, (reteta['id'], reteta['titlu']))
            conn.commit()

            return True, f"Reteta '{reteta['titlu']}' a fost salvata!"

        except Error as e:
            return False, f"Eroare MySQL: {e}"
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def get_favorite(self):
        #Returneaza o lista cu toate retetele salvate.
        conn = DatabaseConnection.get_connection()
        if conn is None:
            return []

        try:
            cursor = conn.cursor(dictionary=True)  # Returneaza ca dictionar {'titlu': 'Pui..'}
            cursor.execute("SELECT * FROM retete_favorite ORDER BY data_salvarii DESC")
            rezultate = cursor.fetchall()
            return rezultate
        except Error as e:
            print(f"Eroare la citire favorite: {e}")
            return []
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def sterge_reteta(self, id_themealdb):
        # Sterge o reteta din baza de date bazat pe ID-ul API.
        conn = DatabaseConnection.get_connection()
        if conn is None:
            return False, "Fara conexiune la baza de date."

        try:
            cursor = conn.cursor()
            # Executam stergerea
            query = "DELETE FROM retete_favorite WHERE id_themealdb = %s"
            cursor.execute(query, (id_themealdb,))
            conn.commit()

            # Verificam daca s-a sters ceva (rowcount > 0)
            if cursor.rowcount > 0:
                return True, "Reteta a fost stearsa din favorite."
            else:
                return False, "Reteta nu a fost gasita pentru a fi stearsa."

        except Error as e:
            return False, f"Eroare SQL: {e}"
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def este_favorita(self, id_themealdb):
        # Verifica rapid daca o reteta e deja salvata (pentru a schimba culoarea butonului).
        conn = DatabaseConnection.get_connection()
        if conn is None:
            return False

        try:
            cursor = conn.cursor()
            query = "SELECT id FROM retete_favorite WHERE id_themealdb = %s"
            cursor.execute(query, (id_themealdb,))
            rezultat = cursor.fetchone()
            # Returneaza True daca exista, False daca nu
            return rezultat is not None
        except Error:
            return False
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()