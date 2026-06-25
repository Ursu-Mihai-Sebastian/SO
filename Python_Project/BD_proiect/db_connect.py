import mysql.connector
from mysql.connector import Error
from Utile.config import DB_CONFIG

class DatabaseConnection:
    @staticmethod
    def get_connection():
        #Creeaza si returneaza o conexiune la baza de date.
        try:
            connection = mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                database=DB_CONFIG['database']
            )
            if connection.is_connected():
                return connection
        except Error as e:
            print(f"Eroare la conectarea MySQL: {e}")
            return None

    @staticmethod
    def close_connection(connection):
        #Inchide conexiunea daca este deschisa
        if connection and connection.is_connected():
            connection.close()
            # print("Conexiunea MySQL a fost inchisa.")