import mysql.connector
class DatabaseManager:

    def __init__(self):
        self.conn = None 

    @staticmethod
    def create_connection(host="localhost", user="user", password="admin", database="stockifyfinal"):

        try:
            return mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
        except mysql.connector.Error as err:
            raise ValueError("Failed to connect to database: {}".format(err)) from err

    def connect_to_database(self):
        if not self.conn:
            self.conn = DatabaseManager.create_connection()
        return self.conn

    def create_tables(self,conn):
       cursor = self.conn.cursor()
       cursor.execute('''
           CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY AUTO_INCREMENT,
               username TEXT UNIQUE,
               password TEXT,
               role TEXT
           )
       ''')
       cursor.execute('''
           CREATE TABLE IF NOT EXISTS suppliers (
               id INTEGER PRIMARY KEY AUTO_INCREMENT,
               name TEXT UNIQUE,
               contact_information TEXT,
               email TEXT
           )
       ''')
       cursor.execute('''
           CREATE TABLE IF NOT EXISTS products (
               id INTEGER PRIMARY KEY AUTO_INCREMENT,
               name TEXT UNIQUE,
               quantity INTEGER,
               barcode TEXT,
               supplier_id INTEGER,
               FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
           )
       ''')
       cursor.execute('''
           CREATE TABLE IF NOT EXISTS transactions (
               id INTEGER PRIMARY KEY AUTO_INCREMENT,
               product_id INTEGER,
               product_name TEXT,
               quantity INTEGER,
               type TEXT,
               transaction_date DATE,
               FOREIGN KEY(product_id) REFERENCES products(id)
           )
       ''')
       self.conn.commit()
