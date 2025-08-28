import hashlib
from Database import DatabaseManager
import mysql.connector
from mysql.connector import Error

class AuthenticationSystem:
    def __init__(self):
        self.database_manager = DatabaseManager()  # instance of the DatabaseManager class
        self.connection = self.database_manager.connect_to_database()

    def hash_password(self, password):
        # Hash the password using SHA-256
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        return hashed_password

    def authenticate_user(self, username, password):
        try:
            cursor = self.connection.cursor()
            # hash the input password and verify it with the hashed password in the db 
            hashed_password = self.hash_password(password)
            cursor.execute("SELECT username, role, password FROM users WHERE BINARY username = %s", (username,))
            user = cursor.fetchone()
            if user and user[2] == hashed_password:
                # returning user[1] means returning the "role" of the user 
                return True, user[1]
            else:
                return False, None

        except mysql.connector.Error as e:
            print(f"Error authenticating user: {e}")
            return False, None
        finally:
            cursor.close()

    def register_user(self, username, password, role):
        try:
            cursor = self.connection.cursor()
            # Hash the password before inserting into the db
            hashed_password = self.hash_password(password)
            cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, hashed_password, role))
            self.connection.commit()
            return True
        except mysql.connector.Error as e:
            print(f"Error registering user: {e}")
            return False
        finally:
            cursor.close()
