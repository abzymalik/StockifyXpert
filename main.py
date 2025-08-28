from doctest import master
import tkinter as tk
from tkinter import Label, ttk, messagebox
import mysql.connector
import customtkinter as ctk
from tkinter import BOTTOM, TOP, VERTICAL, messagebox
from mysql.connector import Error
from tkinter import END
import datetime
import tkinter.simpledialog as simpledialog
import re
from authentication_system import AuthenticationSystem
from Database import DatabaseManager
from translator import LanguageManager

class InventoryManagementSystem:

    def __init__(self, master):
        self.master = master
        self.master.title("StockifyXpert")
        ctk.set_appearance_mode("dark") 
        self.logged_in_role = None
        self.role_listbox = None
        self.transaction_stack=[]
        self.cart = []  
        database_manager = DatabaseManager()  # class instance
        self.conn = database_manager.connect_to_database()  # Call instance
        database_manager.create_tables(self.conn)
        
        self.auth_system = AuthenticationSystem()
        self.language_manager = LanguageManager()
        self.create_language_selection_page()
        self.target_language = "en"

    def create_language_selection_page(self):
        self.clear_frame(self.master) 
        self.language_frame = ctk.CTkFrame(self.master)
        self.language_frame.pack(fill='both', expand=True , pady=20,padx=20)

        self.language_label = ctk.CTkLabel(self.language_frame, text="Select Language", font=("Helvetica", 20))
        self.language_label.pack(pady=20)

        self.language_combobox = ttk.Combobox(self.language_frame, values=["English", "Spanish", "French" , "Urdu"])
        self.language_combobox.pack(pady=10)
        self.language_combobox.set("English") 

        self.language_button = ctk.CTkButton(self.language_frame, text="Select", command=self.select_language)
        self.language_button.pack(pady=20)

    def select_language(self):
        selected_language = self.language_combobox.get()
        self.language_manager.select_language(selected_language)
        self.create_login_page()

    def translate_text(self, text, target_language='en'):
        # Use the translator to translate the text to the target language
        return self.language_manager.translate_text(text)

    def create_login_page(self):
        self.clear_frame(self.master) 
        
        self.login_frame = ctk.CTkFrame(self.master)
        self.login_frame.pack(fill='both', expand=True)
        
        self.login_label = ctk.CTkLabel(self.login_frame, text=self.translate_text('User Login', target_language=self.target_language), font=("Helvetica", 20))
        self.login_label.pack(pady=20,padx=100)

        self.username_label = ctk.CTkLabel(self.login_frame, text=self.translate_text('Username', target_language=self.target_language))
        self.username_label.pack()
        self.username_entry = ctk.CTkEntry(self.login_frame)
        self.username_entry.pack()

        self.password_label = ctk.CTkLabel(self.login_frame, text=self.translate_text('Password', target_language=self.target_language))
        self.password_label.pack()
        self.password_entry = ctk.CTkEntry(self.login_frame, show="*")
        self.password_entry.pack()

        self.login_button = ctk.CTkButton(self.login_frame, text=self.translate_text('Login', target_language=self.target_language), command=self.login)
        self.login_button.pack(pady=20)

        self.new_user_button = ctk.CTkButton(self.login_frame, text=self.translate_text('New User', target_language=self.target_language), command=self.show_register_window)
        self.new_user_button.pack(pady=10)

    def show_register_window(self):
        self.clear_frame(self.master) 
        
        self.register_frame = ctk.CTkFrame(self.master)
        self.register_frame.pack(fill='both', expand=True)
        
        self.register_label = ctk.CTkLabel(self.register_frame, text=self.translate_text('Register New User', target_language=self.target_language), font=("Helvetica", 20))
        self.register_label.pack(pady=20,padx=100)

        self.username_label = ctk.CTkLabel(self.register_frame, text=self.translate_text('Username', target_language=self.target_language))
        self.username_label.pack()
        self.username_entry = ctk.CTkEntry(self.register_frame)
        self.username_entry.pack()

        self.password_label = ctk.CTkLabel(self.register_frame, text=self.translate_text('Password', target_language=self.target_language))
        self.password_label.pack()
        self.password_entry = ctk.CTkEntry(self.register_frame, show="*")
        self.password_entry.pack()

        self.role_label = ctk.CTkLabel(self.register_frame, text='Role')
        self.role_label.pack()
        self.role_var = tk.StringVar()
        self.role_dropdown = ttk.Combobox(self.register_frame, textvariable=self.role_var, values=['Admin', 'Staff'])
        self.role_dropdown.pack()

        self.register_button = ctk.CTkButton(self.register_frame, text=self.translate_text('Register', target_language=self.target_language), command=self.register)
        self.register_button.pack(pady=5)

        self.back_button = ctk.CTkButton(self.register_frame, text=self.translate_text('Back to Login', target_language=self.target_language), command=self.back_to_login)
        self.back_button.pack(pady=10)

    def back_to_login(self):
        self.create_login_page()

    def register(self):
        try:
            username = self.username_entry.get()
            password = self.password_entry.get()
            role = self.role_var.get()
            # Check if any field is empty
            if not username or not password or not role:
                messagebox.showerror(
                    self.translate_text('Registration Failed', target_language=self.target_language), 
                    self.translate_text('Please enter username, password, and role.', target_language=self.target_language)
                )
                return
            success = self.auth_system.register_user(username, password, role)
            if success:
                messagebox.showinfo(
                    self.translate_text('Registration Successful', target_language=self.target_language), 
                    self.translate_text('User registered successfully.', target_language=self.target_language)
                )
                # After successful registration, show the login page again
                self.back_to_login()
            else:
                messagebox.showerror(
                    self.translate_text('Registration Failed', target_language=self.target_language), 
                    self.translate_text('Username already exists.', target_language=self.target_language)
                )
        except Exception as e:
            print(e)
            messagebox.showerror(
                self.translate_text('Registration Failed', target_language=self.target_language), 
                self.translate_text('An error occurred during registration.', target_language=self.target_language)
            )

    def login(self):
        try:
            username = self.username_entry.get()
            password = self.password_entry.get()
            if not username or not password:
                messagebox.showerror(
                    self.translate_text('Login Failed', target_language=self.target_language), 
                    self.translate_text('Please enter both username and password.', target_language=self.target_language)
                )
                return
            success, role = self.auth_system.authenticate_user(username, password)
            if success:
                self.current_user = username
                self.logged_in_role = role
                self.create_widgets()
            else:
                messagebox.showerror(
                self.translate_text('Login Failed', target_language=self.target_language), 
                self.translate_text('Invalid username or password.', target_language=self.target_language)
            )
        except Exception as e:
            print(e)
            messagebox.showerror(
                self.translate_text('Login Failed', target_language=self.target_language), 
                self.translate_text('Invalid username or password.', target_language=self.target_language)
            )

    def create_widgets(self):
        self.clear_frame(self.master) 
        self.welcomelabel= ctk.CTkLabel(self.master, text= (self.translate_text('Welcome', target_language=self.target_language)+" "+self.current_user ))
        self.welcomelabel.pack()
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill='both', expand=True)
        
        self.inventory_tab = ctk.CTkFrame(self.notebook)
        self.transaction_tab = ctk.CTkFrame(self.notebook)
        self.user_management_tab = ctk.CTkFrame(self.notebook)
        self.supplier_management_tab = ctk.CTkFrame(self.notebook)

        self.notebook.add(self.inventory_tab, text= self.translate_text('Inventory', target_language=self.target_language))
        self.notebook.add(self.transaction_tab, text= self.translate_text('Transactions', target_language=self.target_language))
        self.notebook.add(self.user_management_tab, text= self.translate_text('User Management', target_language=self.target_language))
        self.notebook.add(self.supplier_management_tab, text= self.translate_text('Supplier Management', target_language=self.target_language)) 
        
        # Inventory Tab
        self.create_inventory_tab()

        # Transaction Tab
        self.create_transaction_tab()

        # User Management Tab
        self.create_user_management_tab()

        # Supplier Management Tab
        self.create_supplier_management_tab()

    def logout(self):
            self.clear_frame(self.master)
            self.create_login_page()
# CREATE INVENTORY TAB ############################################################################################################

    def create_inventory_tab(self):
        self.inventory_frame = ctk.CTkLabel(self.inventory_tab, text= self.translate_text('Inventory Management', target_language=self.target_language), font=("Helvetica", 20))
        self.inventory_frame.grid(row=0, column=0, sticky="nsew")
        # Create GUI components for managing inventory

        self.product_tree = ttk.Treeview(self.inventory_frame, columns=("ID", "Name", "Quantity", "Barcode", "Supplier"))
        self.product_tree.grid(row=1, column=0, sticky="nsew")

        self.product_tree.heading("#0", text="Index")
        self.product_tree.heading("#1", text="ID")
        self.product_tree.heading("#2", text=self.translate_text('Name', target_language=self.target_language))
        self.product_tree.heading("#3", text=self.translate_text('Quantity', target_language=self.target_language))
        self.product_tree.heading("#4", text=self.translate_text('Barcode', target_language=self.target_language))
        self.product_tree.heading("#5", text=self.translate_text('Supplier ID', target_language=self.target_language))

        self.refresh_inventory_list()

        button_frame = ctk.CTkFrame(self.inventory_frame)
        button_frame.grid(row=2, column=0, padx=5, pady=5)

        add_button = ctk.CTkButton(button_frame, text=self.translate_text('Add Product', target_language=self.target_language), command=self.add_product)
        add_button.grid(row=0, column=0, padx=5, pady=5)

        edit_button = ctk.CTkButton(button_frame, text=self.translate_text('Edit Product', target_language=self.target_language), command=self.edit_product)
        edit_button.grid(row=0, column=1, padx=5, pady=5)

        delete_button = ctk.CTkButton(button_frame, text= self.translate_text('Delete Product', target_language=self.target_language), command=self.delete_product)

        delete_button.grid(row=0, column=2, padx=5, pady=5)

        search_frame = ctk.CTkFrame(self.inventory_frame)
        search_frame.grid(row=3, column=0, columnspan=3, padx=5, pady=5)

        # Add search label, entry, and button inside the search frame
        self.search_label = ctk.CTkLabel(search_frame, text=self.translate_text('Search :', target_language=self.target_language))
        self.search_label.grid(row=0, column=0, padx=5, pady=5)
        self.search_entry = ctk.CTkEntry(search_frame)
        self.search_entry.grid(row=0, column=1, padx=5, pady=5)
        self.search_button = ctk.CTkButton(search_frame, text=self.translate_text('Search :', target_language=self.target_language), command=self.search_products)
        self.search_button.grid(row=0, column=2, padx=5, pady=5)

        logout_button = ctk.CTkButton(self.inventory_frame, text= self.translate_text('Logout', target_language=self.target_language), command=self.logout)
        logout_button.grid(row=4, column=0, padx=5, pady=5)
        
    def refresh_inventory_list(self):
        # to refresh the inventory treeview if any changes are made 
        # delete the previous tree and create a new one
        self.product_tree.delete(*self.product_tree.get_children())
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products")
        rows = cursor.fetchall()
        # for loop to iterate over the rows
        # enumerate function assigns an index starting from 1 to all the rows
        for index, row in enumerate(rows, start=1):
            self.product_tree.insert("", "end", text=str(index), values=row)
        cursor.close()

    def add_product(self):
        # Create a new window for adding product
        add_product_window = tk.Toplevel(self.master)
        add_product_window.title(self.translate_text('Add Product', target_language=self.target_language))

        # Create labels and entry fields
        tk.Label(add_product_window, text=self.translate_text('Name:', target_language=self.target_language)).grid(row=0, column=0, padx=5, pady=5)
        name_entry = ctk.CTkEntry(add_product_window)
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(add_product_window, text=self.translate_text('Quantity:', target_language=self.target_language)).grid(row=1, column=0, padx=5, pady=5)
        quantity_entry = ctk.CTkEntry(add_product_window)
        quantity_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(add_product_window, text=self.translate_text('Barcode:', target_language=self.target_language)).grid(row=3, column=0, padx=5, pady=5)
        barcode_entry = ctk.CTkEntry(add_product_window)
        barcode_entry.grid(row=3, column=1, padx=5, pady=5)

        # Fetch supplier names and ids from the database
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name FROM suppliers")
        suppliers = cursor.fetchall()
        cursor.close()
        supplier_options = {name: id for id, name in suppliers}
        if not suppliers:
            # If there are no suppliers, display a message and provide an option to add a new supplier
            messagebox.showinfo('Info', 
                self.translate_text('There are no suppliers available. Please add a supplier first.', 
                target_language=self.target_language))
            add_product_window.destroy()
            return

        tk.Label(add_product_window, text=self.translate_text('Supplier:', target_language=self.target_language)).grid(row=4, column=0, padx=5, pady=5)
        selected_supplier = tk.StringVar(add_product_window)
        selected_supplier.set(self.translate_text('Select Supplier', target_language=self.target_language))
        supplier_select = tk.OptionMenu(add_product_window, selected_supplier, *supplier_options.keys())
        supplier_select.grid(row=4, column=1, padx=5, pady=5)

        # Function to add product to database
        def add_to_database():
            try:
                # Get data from entry fields
                name = name_entry.get()
                quantity = int(quantity_entry.get())
                barcode = barcode_entry.get()
                selected_supplier_name = selected_supplier.get()
                supplier_id = supplier_options[selected_supplier_name]

                # Validate data
                if not name:
                    messagebox.showerror('Error', self.translate_text('Please enter a product name', target_language=self.target_language))
                    return
                if not 0 < int(quantity) <= 100:
                    messagebox.showerror('Error', self.translate_text('Quantity must be between 1 and 100', target_language=self.target_language))
                    return
                if not barcode:
                    messagebox.showerror('Error', self.translate_text('Please enter a barcode', target_language=self.target_language))
                    return
               # Insert data into database
                cursor = self.conn.cursor()
                cursor.execute("INSERT INTO products (name, quantity, barcode, supplier_id) VALUES (%s, %s, %s, %s)",
                            (name, quantity, barcode, supplier_id))
                self.conn.commit()
                cursor.close()

                # Close add product window and refresh inventory list
                add_product_window.destroy()
                self.refresh_inventory_list()
            # if the try block has any error or exception and doesnt run:
            except ValueError:
                messagebox.showerror('Error', self.translate_text('Invalid quantity. Please enter a valid number.', target_language=self.target_language))
            except KeyError:
                messagebox.showerror('Error', self.translate_text('Please select a supplier', target_language=self.target_language))
            except Exception as e:
                messagebox.showerror('Error', self.translate_text(f'Failed to add product: {e}', target_language=self.target_language))
        # Create add product button
        add_button = ctk.CTkButton(add_product_window, text=self.translate_text('Add', target_language=self.target_language), command=add_to_database)
        add_button.grid(row=5, columnspan=2, padx=5, pady=5)

    def edit_product(self):

        selected_item = self.product_tree.selection()
        # an item needs to be selected from the treeview 
        if not selected_item:
            messagebox.showinfo(self.translate_text('Select Product', 
            target_language=self.target_language), 
            self.translate_text('Please select a product to edit', 
            target_language=self.target_language))
            return

        # Get the selected product's ID
        product_id = self.product_tree.item(selected_item, "values")[0]

        # Fetch product details from the database
        cursor = self.conn.cursor()
        cursor.execute("SELECT name, quantity, barcode FROM products WHERE id = %s", (product_id,))
        product_data = cursor.fetchone()
        cursor.close()
        if not product_data:
            messagebox.showinfo(self.translate_text('Product Not Found', 
            target_language=self.target_language), 
            self.translate_text('Product with the specified ID not found.', 
            target_language=self.target_language))
            self.refresh_inventory_list()
            return

        # Create a new window for editing product
        edit_product_window = tk.Toplevel(self.master)
        edit_product_window.title(self.translate_text('Edit Product', target_language=self.target_language))

        # Create labels and entry fields
        tk.Label(edit_product_window, text=self.translate_text('Name:', target_language=self.target_language)).grid(row=0, column=0, padx=5, pady=5)
        name_entry = ctk.CTkEntry(edit_product_window)
        name_entry.insert(0, product_data[0])
        name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(edit_product_window, text=self.translate_text('Quantity', target_language=self.target_language)).grid(row=1, column=0, padx=5, pady=5)
        quantity_entry = ctk.CTkEntry(edit_product_window)
        quantity_entry.insert(0, product_data[1])
        quantity_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(edit_product_window, text=self.translate_text('Barcode', target_language=self.target_language)).grid(row=3, column=0, padx=5, pady=5)
        barcode_entry = ctk.CTkEntry(edit_product_window)
        barcode_entry.insert(0, product_data[2])
        barcode_entry.grid(row=3, column=1, padx=5, pady=5)
        
        def update_product():
            new_name = name_entry.get()
            new_quantity = quantity_entry.get()
            new_barcode = barcode_entry.get()
            # Update the product in the database
            cursor = self.conn.cursor()
            cursor.execute("UPDATE products SET name = %s, quantity = %s,  barcode = %s WHERE id = %s", 
                        (new_name, new_quantity, new_barcode, product_id))
            self.conn.commit()
            cursor.close()
            messagebox.showinfo(
                self.translate_text(
                    'Success', target_language=self.target_language), 
                self.translate_text(
                    'Product updated successfully.', target_language=self.target_language)
                )
            edit_product_window.destroy()
            self.refresh_inventory_list()

        confirm_button = ctk.CTkButton(
            edit_product_window, 
            text=self.translate_text(
                'Confirm', target_language=self.target_language), 
                command=update_product
                )
        confirm_button.grid(row=5, columnspan=2, padx=5, pady=5)
    
    def search_products(self):
        search_query = self.search_entry.get()
        cursor = self.conn.cursor()
        # SQL query to search for products based on the name or barcode
        query = "SELECT * FROM products WHERE name LIKE %s OR barcode LIKE %s"
        cursor.execute(query, (f"%{search_query}%", f"%{search_query}%"))
        # Update the product list based on the search results
        self.product_tree.delete(*self.product_tree.get_children())
        rows = cursor.fetchall()
        for index, row in enumerate(rows, start=1):
            self.product_tree.insert("", "end", text=str(index), values=row)
        cursor.close()
    
    def delete_product(self):
        selected_product = self.get_selected_product()
        if selected_product:
            # the productID is used as a foriegn key in the transactions table
            # if a product exists in any transaction row, the product cannot be deleted directly. 
            # That's why we'll have to delete the transactions containing the product first

            # Ask for confirmation
            confirmation = messagebox.askyesno(
                self.translate_text('Confirm Deletion', target_language=self.target_language),
                self.translate_text('Are you sure you want to delete this product? '
                                    'All transactions containing this product will also be deleted.', 
                                    target_language=self.target_language)
            )
            if confirmation:
                try:
                    cursor = self.conn.cursor()

                    # Delete all transactions containing the selected product
                    delete_transactions_query = "DELETE FROM transactions WHERE product_id = %s"
                    cursor.execute(delete_transactions_query, (selected_product,))

                    # Delete the product
                    delete_product_query = "DELETE FROM products WHERE id = %s"
                    cursor.execute(delete_product_query, (selected_product,))

                    self.conn.commit()
                    cursor.close()

                    messagebox.showinfo(
                        self.translate_text('Success', target_language=self.target_language),
                        self.translate_text('Product and associated transactions deleted successfully.', 
                                            target_language=self.target_language)
                    )    
                    self.refresh_inventory_list()
                except mysql.connector.Error as e:
                    print(f"Error deleting product: {e}")
                    messagebox.showerror(
                        self.translate_text('Error', target_language=self.target_language), 
                        self.translate_text('An error occurred while deleting the product.', 
                                            target_language=self.target_language)
                    )
                finally:
                    if cursor:
                        cursor.close()
        else:
            messagebox.showinfo(
                self.translate_text('No Product Selected', target_language=self.target_language), 
                self.translate_text('Please select a product to delete.', 
                                    target_language=self.target_language)
            )

    def get_selected_product(self):
        selected_item = self.product_tree.selection() 
        if selected_item:
            # The first column in the treeview represents the product ID
            product_id = self.product_tree.item(selected_item, "values")[0]
            return product_id
        else:
            return None

# CREATE TRANSACTION TAB ############################################################################################################

    def create_transaction_tab(self):
        self.transaction_frame = ctk.CTkLabel(self.transaction_tab, text=self.translate_text('Transaction Management', target_language=self.target_language),font=("Helvetica", 20))
        self.transaction_frame.grid(row=0, column=0, sticky="nsew" ,padx=10, pady=10)
        
        self.table = ctk.CTkFrame(self.transaction_frame)
        self.table.grid(row=1, column=0, sticky="nsew")

        self.left_frame = ctk.CTkFrame(self.table)
        self.left_frame.grid(row=0, column=0, padx=10, pady=10)

        label_product_list = ctk.CTkLabel(self.left_frame, 
            text= self.translate_text('Products', target_language=self.target_language), 
            font=("Helvetica", 16))
        label_product_list.grid(row=0, column=0,padx=10, pady=10)
    
        self.product_list_tree = ttk.Treeview(self.left_frame)
        self.product_list_tree.grid(row=1, column=0, padx=5)

        self.product_list_tree["columns"] = ("Name", "Quantity")
        self.product_list_tree.column("#0", width=0, stretch=tk.NO)
        self.product_list_tree.column("Name", anchor=tk.W, width=200)
        self.product_list_tree.column("Quantity", anchor=tk.W, width=100)
        self.product_list_tree.heading("Name", text=self.translate_text('Name', target_language=self.target_language))
        self.product_list_tree.heading("Quantity", text=self.translate_text('Quantity', target_language=self.target_language))

        add_to_cart_button = ctk.CTkButton(
            self.left_frame, 
            text=self.translate_text('Add to Cart', target_language=self.target_language), 
            command=self.add_to_cart)
        add_to_cart_button.grid(row=2, column=0, padx=5, pady=5)

        view_rec_transactions_button = ctk.CTkButton(
            self.left_frame, 
            text=self.translate_text('View Recent Transactions', target_language=self.target_language), 
            command=self.view_recenttransactions)
        view_rec_transactions_button.grid(row=3, column=0, padx=10, pady=10)

        self.right_frame = ctk.CTkFrame(self.table)
        self.right_frame.grid(row=0, column=2, padx=10, pady=10)

        label_cart = ctk.CTkLabel(self.right_frame, 
            text= self.translate_text('Cart', target_language=self.target_language), 
            font=("Helvetica", 16))
        label_cart.grid(row=0, column=0, padx=10, pady=10) 
        self.cart_tree = ttk.Treeview(self.right_frame) 
        self.cart_tree.grid(row=1, column=0, padx=5)
        self.cart_tree["columns"] = ("Product", "Quantity")
        self.cart_tree.column("#0", width=0, stretch=tk.NO) 
        self.cart_tree.column("Product", anchor=tk.W, width=200)
        self.cart_tree.column("Quantity", anchor=tk.W, width=100)
        self.cart_tree.heading("Product", text=self.translate_text('Items', target_language=self.target_language))
        self.cart_tree.heading("Quantity", text=self.translate_text('Quantity', target_language=self.target_language))
        
        button_frame = ctk.CTkFrame(self.right_frame)
        button_frame.grid(row=2, column=0 )

        buy_button = ctk.CTkButton(
            button_frame, 
            text=self.translate_text('Buy', target_language=self.target_language), 
            command=self.buy_products)
        buy_button.grid(row=0, column=0, padx=5, pady=5)

        sell_button = ctk.CTkButton(
            button_frame, 
            text=self.translate_text('Sell', target_language=self.target_language), 
            command=self.sell_products)
        sell_button.grid(row=0, column=1, padx=5, pady=5)

        view_transactions_button = ctk.CTkButton(
            self.right_frame, 
            text=self.translate_text('View Transaction History', target_language=self.target_language), 
            command=self.display_transactions)
        view_transactions_button.grid(row=3, column=0, padx=10, pady=10)

        logout_button = ctk.CTkButton(self.transaction_frame, text= self.translate_text('Logout', target_language=self.target_language), command=self.logout)
        logout_button.grid(row=3, column=0, padx=5, pady=5)

        # Fetch products from the database and populate the product listbox
        self.fetch_products_from_database()
        self.populate_product_listbox()

    def populate_product_listbox(self):
        # Populate the LIST of products in the transaction tab
        self.product_list_tree.delete(*self.product_list_tree.get_children())
        cursor = self.conn.cursor()
        cursor.execute("SELECT name, quantity FROM products")
        rows = cursor.fetchall()
        cursor.close()
        for index, row in enumerate(rows, start=1):
            self.product_list_tree.insert("", "end", text=str(index), values=row)

    def add_to_cart(self):
        try:
            selected_items = self.product_list_tree.selection()
            for item in selected_items:
                # Get the name and quantity of the selected product
                product_name = self.product_list_tree.item(item, "values")[0]            
                # Ask for quantity and proceed if not None
                quantity = self.ask_quantity(product_name)
                if quantity is not None:
                    # Check if the product already exists in the cart
                    exists = False
                    for cart_item in self.cart:
                        if cart_item['name'] == product_name:
                            exists = True
                            # Update the quantity if it already exists
                            cart_item['quantity'] += quantity
                            break
                    if not exists:
                        self.cart.append({"name": product_name, "quantity": quantity})
                    # Update the cart display
                    found = False
                    for cart_item_id in self.cart_tree.get_children():
                        if self.cart_tree.item(cart_item_id, "text") == product_name:
                            # If the product exists, update its quantity
                            self.cart_tree.set(cart_item_id, "Quantity", cart_item['quantity'])
                            found = True
                            break
                    if not found:
                        self.cart_tree.insert("", "end", text="", values=(product_name, quantity))
        
        except Exception as e:
            messagebox.showerror(
                            self.translate_text('Error', target_language=self.target_language), 
                            self.translate_text('Something went wrong!', target_language=self.target_language))
            print(f"An error occurred: {e}")

    def ask_quantity(self, product_name):
        while True:
            translated_product_name = self.translate_text(product_name, target_language=self.target_language)
            translated_prompt = self.translate_text(f"How many {translated_product_name} do you want to add to the cart?", target_language=self.target_language)

            quantity = simpledialog.askinteger(
                self.translate_text("Quantity", target_language=self.target_language),
                translated_prompt,
                parent=self.master
)
            # quantity = simpledialog.askinteger(
            #     "Quantity",
            #     f"How many {product_name} do you want to add to the cart?",
            #     parent=self.master
            # )
            if quantity is None:
                return None
            if 0 <= quantity <= 100:
                return quantity
            else:
                messagebox.showerror(
                    self.translate_text("Invalid Quantity", target_language=self.target_language),
                    self.translate_text("Please enter a quantity between 0 and 100.", target_language=self.target_language)
                )

    def buy_products(self):
        try:
            # Check if the quantity is valid
            for item in self.cart:
                existing_quantity = self.get_existing_quantity(item['name'])
                total_quantity = existing_quantity + item['quantity']
                if item['quantity'] < 0 or total_quantity > 100:
                    messagebox.showerror(
                            self.translate_text('Invalid Quantity', target_language=self.target_language), 
                            self.translate_text('Quantity should be between 0 and 100.', target_language=self.target_language))
                    return

            # Update the inventory in the database
            for item in self.cart:
                existing_quantity = self.get_existing_quantity(item['name'])
                new_quantity = existing_quantity + item['quantity']
                self.update_inventory_in_database(item['name'], new_quantity)
                self.save_transaction_to_database("Buy", item['name'], item['quantity'])

            # Add the transaction to the stack
            transaction_details = {"type": "buy", "items": self.cart}
            self.transaction_stack.append(transaction_details)
            # print("transaction stack: ")
            # print(self.transaction_stack)
            
            print("Buying products...")
            self.clear_cart()
        except IndexError:
            print("No transactions to process.")

    def sell_products(self):
        try:
            for item in self.cart:
                product_name = item['name']
                existing_quantity = self.get_existing_quantity(product_name)
                desired_quantity = item['quantity']
                # check the quantity in the inventory. It shouldn't be less than the desired quantity.
                if existing_quantity is not None:
                    new_quantity = existing_quantity - desired_quantity
                    if new_quantity >= 0:
                        # Update inventory in the database
                        self.update_inventory_in_database(product_name, new_quantity)
                        # Store the transaction in the stack
                        self.transaction_stack.append({"type": "sell", "product_name": product_name, "quantity": desired_quantity})
                        self.save_transaction_to_database("Sell", item['name'], item['quantity'])
                    else:
                        messagebox.showerror(
                            self.translate_text('Not Enough', target_language=self.target_language), 
                            self.translate_text('Not enought quantity in inventory to sell.', target_language=self.target_language))
                else:
                    messagebox.showerror(
                            self.translate_text('Error', target_language=self.target_language), 
                            self.translate_text('Product not found in inventory', target_language=self.target_language))            
            print("Selling products...")
            self.clear_cart()
        except IndexError:
            print("No transactions to process.")
    
    def get_existing_quantity(self, product_name):
        for product in self.products:
            if product['name'] == product_name:
                return product['quantity']
        return 0
    
    def save_transaction_to_database(self, transaction_type, product_name, quantity):
        
        try:
            current_time = datetime.datetime.now()
            cursor = self.conn.cursor()
            cursor.execute("SELECT id FROM products WHERE name = %s", (product_name,))
            product_id = cursor.fetchone()[0]
            cursor.execute("INSERT INTO transactions (product_id, type, product_name, quantity, transaction_date) VALUES (%s, %s, %s, %s, %s)",
                   (product_id, transaction_type, product_name, quantity, current_time))
            self.conn.commit()
            cursor.close()
            print("Transaction saved to database successfully!")
        except Error as e:
            print("Error saving transaction to database:", e)

    def update_inventory_in_database(self, product_name, new_quantity):
        # Change the quantity in the db after buying or selling the product
        cursor = self.conn.cursor()
        cursor.execute("UPDATE products SET quantity = %s WHERE name = %s", (new_quantity, product_name))
        self.conn.commit()
        cursor.close()

    def clear_cart(self):
        # Clear the cart
        self.cart = []
        self.cart_tree.delete(*self.cart_tree.get_children())

    def fetch_products_from_database(self):
        # Fetch products from the database
        cursor = self.conn.cursor()
        cursor.execute("SELECT name, quantity FROM products")
        self.products = [dict(zip(('name', 'quantity'), row)) for row in cursor.fetchall()]
        cursor.close()
    
    def view_recenttransactions(self):
            # Create a new window to display transactions
            self.transactions_window = tk.Toplevel(self.master)
            self.transactions_window.title("Transactions")        
            self.transaction_tree = ttk.Treeview(self.transactions_window, columns=("ID", "Type", "Product", "Quantity"), show="headings")
            self.transaction_tree.heading("ID", text="ID")
            self.transaction_tree.heading("Type", text=self.translate_text('Type', target_language=self.target_language))
            self.transaction_tree.heading("Product", text=self.translate_text('Product', target_language=self.target_language))
            self.transaction_tree.heading("Quantity", text=self.translate_text('Quantity', target_language=self.target_language))
            # Add a vertical scrollbar
            self.scrollbar = ttk.Scrollbar(self.transactions_window, orient="vertical", command=self.transaction_tree.yview)
            self.transaction_tree.configure(yscrollcommand=self.scrollbar.set)
            self.scrollbar.pack(side="right", fill="y")

            # Since we're using stack, 
            # only the recent transactions that happened in the current session will be stored and can be undone

            # Retrieve the list of transactions
            transactions = self.transaction_stack 
            # Iterate through each transaction
            for i, transaction in enumerate(transactions):
                
                transaction_type = transaction["type"]
                items = transaction.get("items", [])  # Get the list of items, or an empty list if 'items' key is missing
                for j, item in enumerate(items):
                    product_name = item.get("name", "N/A")
                    quantity = item.get("quantity", "N/A")
                    # Populating the Treeview
                    self.transaction_tree.insert("", "end", values=(i+1, transaction_type, product_name, quantity))
            
            self.transaction_tree.pack(expand=True, fill=tk.BOTH)
            # Button to undo the recent transaction
            self.undo_button = ctk.CTkButton(
                self.transactions_window, 
                text= self.translate_text('Undo Recent Transaction', target_language=self.target_language),
                command= self.undo_transaction)
            self.undo_button.pack()

    def undo_transaction(self):
        # Undo the recent transaction
        confirmation = messagebox.askyesno(
            self.translate_text("Confirm Undo", target_language=self.target_language),
            self.translate_text("Are you sure you want to undo the recent transaction?", target_language=self.target_language)
        )
        if confirmation:
            if self.transaction_stack:
                # Remove the recent transaction from the stack
                recent_transaction = self.transaction_stack.pop()
                self.delete_transaction_from_database(recent_transaction)
                # Refresh the list of transactions in the transactions window
                self.refresh_transactions_list()
                messagebox.showinfo(
                    self.translate_text("Undo Successful", target_language=self.target_language),
                    self.translate_text("Recent transaction has been undone.", target_language=self.target_language)
                )
        else:
            messagebox.showinfo(
                self.translate_text("Undo Cancelled", target_language=self.target_language),
                self.translate_text("Undo operation cancelled by user.", target_language=self.target_language)
            )

    def delete_transaction_from_database(self, transaction):
        try:
            cursor = self.conn.cursor()
            # Since we're undoing the latest transaction, retrieve the id of the latest transaction
            cursor.execute("SELECT MAX(id) FROM transactions")
            recent_transaction_id = cursor.fetchone()[0]  # Fetch the maximum id
            cursor.execute("DELETE FROM transactions WHERE id = %s", (recent_transaction_id,))
            self.conn.commit()
            cursor.close()
        except Exception as e:
            print("Error deleting recent transaction from the database:", e)

    def refresh_transactions_list(self):
        # Clear existing items from the treeview
        for item in self.transaction_tree.get_children():
            self.transaction_tree.delete(item)

        # Repopulate the transaction_treeview with updated transactions
        transactions = self.transaction_stack
        for i, transaction in enumerate(transactions):
            product_name = transaction.get("name", "N/A")
            quantity = transaction.get("quantity", "N/A")
            self.transaction_tree.insert("", "end", values=(i+1, transaction["type"], product_name, quantity))
 
    def display_transactions(self):
        
        transactions_window = tk.Toplevel(self.master)
        transactions_window.title(self.translate_text('Transactions', target_language=self.target_language))
        

        self.tree = ttk.Treeview(transactions_window)
        self.tree["columns"] = ("ID", "Product","Name", "Quantity", "Type", "Date")
        self.tree.heading("#0", text="ID")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Product", text="Product ID")
        self.tree.heading("Name", text="Product Name")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Date", text="Date")
        self.tree.grid(row=1, column=0, pady=5,padx=10)

        # Fetch transactions from the database
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM transactions")
        transactions = cursor.fetchall()
        cursor.close()

        # Populate the listbox with transactions
        for transaction in transactions:
            self.tree.insert("", "end", text=transaction[0], values=transaction)        

# CREATE USER MGT TAB ############################################################################################################

    def create_user_management_tab(self):
        # Create a frame for user management
        self.user_management_frame = ctk.CTkFrame(self.user_management_tab)
        self.user_management_frame.pack(fill='both', expand=True)

        # Display logged-in user info
        self.logged_in_user_label = ctk.CTkLabel(self.user_management_frame, text="Username: {}".format(self.current_user), font=("Helvetica", 20))
        self.logged_in_user_label.pack( pady=10, padx=10 )

        self.logged_in_role_label = ctk.CTkLabel(self.user_management_frame, text="Role: {}".format(self.logged_in_role),  font=("Helvetica", 20))
        self.logged_in_role_label.pack( pady=10, padx=10 )

        # Add option to change password
        self.change_password_button = ctk.CTkButton(self.user_management_frame, text=self.translate_text('Change Password', target_language=self.target_language), command=self.change_password)
        self.change_password_button.pack(pady=10, padx=10 )

        logout_button = ctk.CTkButton(self.user_management_frame, text= self.translate_text('Logout', target_language=self.target_language), command=self.logout)
        logout_button.pack( padx=5, pady=5)

        # Option to view User List (for admin)
        
        self.view_user_list_button = ctk.CTkButton(
            self.user_management_frame, 
            text= self.translate_text(
                'View User List', target_language=self.target_language), 
            command=self.view_user_list)
        self.view_user_list_button.pack(pady=10, padx=10 )

    def change_password(self):
        # Create a password change dialog
        password_dialog = tk.Toplevel(self.user_management_frame)
        password_dialog.title("Change Password")
        
        # Add entry fields for current and new passwords
        current_password_label = tk.Label(password_dialog, text=self.translate_text('Enter Current Password:', target_language=self.target_language))
        current_password_label.grid(row=0, column=0, sticky="w", pady=10,padx=10)

        current_password_entry = ctk.CTkEntry(password_dialog, show="*")
        current_password_entry.grid(row=0, column=1, pady=5,padx=5)

        new_password_label = tk.Label(password_dialog, text=self.translate_text('Enter New Password:', target_language=self.target_language))
        new_password_label.grid(row=1, column=0, sticky="w", pady=5,padx=5)

        new_password_entry = ctk.CTkEntry(password_dialog, show="*")
        new_password_entry.grid(row=1, column=1, pady=5,padx=5)

        def handle_change_password():
            current_password = current_password_entry.get()
            new_password = new_password_entry.get()
            try:
                cursor = self.conn.cursor()
                cursor.execute("SELECT password FROM users WHERE username = %s", (self.current_user,))
                result = cursor.fetchone()

                if result:
                    db_password = result[0]
                    # Hash current password before verifying
                    hashed_current_password = self.auth_system.hash_password(current_password)
                    if hashed_current_password == db_password:
                        # hash the new password before updating
                        hashed_new_password = self.auth_system.hash_password(new_password)
                        # Update password in the database
                        cursor.execute("UPDATE users SET password = %s WHERE username = %s", (hashed_new_password, self.current_user))
                        self.conn.commit()
                        messagebox.showinfo(
                            self.translate_text('Password Changed', target_language=self.target_language), 
                            self.translate_text('Password updated successfully.', target_language=self.target_language))
                        password_dialog.destroy()  # Close the dialog after successful password change
                    else:
                        messagebox.showerror(
                            "Error", self.translate_text('Current password is incorrect.', 
                            target_language=self.target_language))
                else:
                    messagebox.showerror(
                        "Error", self.translate_text('User not found.', 
                        target_language=self.target_language))
            except Exception as e:
                print("Database error:", e)
                messagebox.showerror(
                    "Error", self.translate_text('Failed to update password.', 
                    target_language=self.target_language))
            finally:
                cursor.close()

        # Add a button to confirm password change
        change_password_button = ctk.CTkButton(password_dialog, text="Change Password", command=handle_change_password)
        change_password_button.grid(row=2, columnspan=2, pady=10,padx=10)

    def view_user_list(self):
        # Check the Admin role (Only admins are allowed to view the user list)
        if self.logged_in_role != 'Admin':
            messagebox.showerror(
                self.translate_text('Error', target_language=self.target_language), 
                self.translate_text('Permission denied.', target_language=self.target_language)
            )
            return
        # Fetch user data from the database
        cursor = self.conn.cursor()
        cursor.execute("SELECT username, role FROM users")
        users = cursor.fetchall()
        cursor.close()

        # New window for displaying user list
        user_list_window = tk.Toplevel(self.master)
        user_list_window.title("User List")

        # Display user data in a Treeview
        user_tree = ttk.Treeview(user_list_window, columns=("Username", "Role"), show="headings")
        user_tree.heading("Username", text="Username")
        user_tree.heading("Role", text="Role")

        for user in users:
            user_tree.insert("", "end", values=(user[0], user[1]))
        user_tree.pack()  

# CREATE SUPPLIER MGT TAB ############################################################################################################

    def create_supplier_management_tab(self):
        # Create a frame for supplier management
        self.supplier_management_frame = ctk.CTkFrame(self.supplier_management_tab)
        self.supplier_management_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Create a label for the frame
        self.supplier_label = ctk.CTkLabel(self.supplier_management_frame, text=self.translate_text('Supplier Management', target_language=self.target_language), font=("Helvetica", 20))
        self.supplier_label.pack(side=ctk.TOP)

        # Create GUI components for managing suppliers within the frame
        self.supplier_name_label = ctk.CTkLabel(self.supplier_management_frame, text="Supplier Name:")
        self.supplier_name_label.pack()
        self.supplier_name_entry = ctk.CTkEntry(self.supplier_management_frame)
        self.supplier_name_entry.pack()

        self.contact_label = ctk.CTkLabel(self.supplier_management_frame, text="Contact:")
        self.contact_label.pack()
        self.contact_entry = ctk.CTkEntry(self.supplier_management_frame)
        self.contact_entry.pack()

        self.email_label = ctk.CTkLabel(self.supplier_management_frame, text="Email:")
        self.email_label.pack()
        self.email_entry = ctk.CTkEntry(self.supplier_management_frame)
        self.email_entry.pack()

        self.add_supplier_button = ctk.CTkButton(self.supplier_management_frame, text=self.translate_text('Add Supplier', target_language=self.target_language), command=self.add_supplier)
        self.add_supplier_button.pack( padx=5, pady=10)
        self.show_suppliers_button = ctk.CTkButton(self.supplier_management_frame, text=self.translate_text('Show Suppliers List', target_language=self.target_language), command=self.show_suppliers_list)
        self.show_suppliers_button.pack(padx=5, pady=10)

        logout_button = ctk.CTkButton(self.supplier_management_frame, text= self.translate_text('Logout', target_language=self.target_language), command=self.logout)
        logout_button.pack( padx=5, pady=5)

    def validate_email(self, email):
        # Regular expression pattern for validating email
        pattern = r'^\w+([\.-]?\w+)*@\w+([\.-]?\w+)*(\.\w{2,3})+$'
        return re.match(pattern, email) is not None

    def validate_contact(self, contact):
        # Regular expression pattern for validating contact number (10 digits)
        pattern = r'^\d{3}-\d{3}-\d{4}$'
        return re.match(pattern, contact) is not None

    def add_supplier(self):
        # Check the admin role. Only admin users are allowed to add a supplier 
        if self.logged_in_role != 'Admin':
            messagebox.showerror(
                self.translate_text('Error', target_language=self.target_language), 
                self.translate_text('Permission denied. Only admin users can add suppliers.', target_language=self.target_language)
            )
            return
        supplier_name = self.supplier_name_entry.get()
        contact = self.contact_entry.get()
        email = self.email_entry.get()

        # Check if any of the fields are empty
        if not (supplier_name and contact and email):
            messagebox.showerror(
                self.translate_text('Error', target_language=self.target_language), 
                self.translate_text('Please fill in all the fields.', target_language=self.target_language)
            )
            return

        # Validate email format
        if not self.validate_email(email):
            messagebox.showerror(
                self.translate_text('Error', target_language=self.target_language), 
                self.translate_text('Invalid email format.', target_language=self.target_language)
            )
            return

        # Validate contact number format
        if not self.validate_contact(contact):
            messagebox.showerror(
                self.translate_text('Error', target_language=self.target_language), 
                self.translate_text('Invalid contact number format.', target_language=self.target_language)
            )
            return

        try:
            # Add supplier in the database
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO suppliers (name, contact_information, email) VALUES (%s, %s, %s)", (supplier_name, contact, email))
            self.conn.commit()
            messagebox.showinfo(
                self.translate_text('Success', target_language=self.target_language), 
                self.translate_text('Supplier added successfully.', target_language=self.target_language)
            )

            # Clear input fields
            self.supplier_name_entry.delete(0, 'end')
            self.contact_entry.delete(0, 'end')
            self.email_entry.delete(0, 'end')
        except Exception as e:
            messagebox.showerror(
                self.translate_text('Error', target_language=self.target_language), 
                self.translate_text('Failed to add supplier.', target_language=self.target_language)
            )
        finally:
            cursor.close()

    def show_suppliers_list(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM suppliers")
            suppliers = cursor.fetchall()
            
            # Create a new window to display the suppliers' list in a table
            window = tk.Toplevel(self.master)
            window.title(self.translate_text('Suppliers List', target_language=self.target_language))

            # Create a Treeview widget
            tree = ttk.Treeview(window)
            tree["columns"] = ("ID", "Name", "Contact", "Email")
            tree.heading("#0", text="Index ")
            tree.heading("ID", text="Supplier ID " )
            tree.heading("Name", text=self.translate_text('Name ', target_language=self.target_language))
            tree.heading("Contact", text=self.translate_text('Contact ', target_language=self.target_language))
            tree.heading("Email", text=self.translate_text('Email ', target_language=self.target_language))

            # Insert each supplier into the Treeview
            for supplier in suppliers:
                tree.insert("", "end", text=supplier[0], values=(supplier[0], supplier[1], supplier[2], supplier[3]))
            # Function to edit a supplier
            def edit_supplier():
                selected_item = tree.selection()
                if not selected_item:
                    messagebox.showinfo(self.translate_text('Select Supplier', target_language=self.target_language), self.translate_text('Please select a supplier to edit', target_language=self.target_language))
                    return

                supplier_id = tree.item(selected_item, "text")
                supplier_data = tree.item(selected_item, "values")

                # Create a new window for editing supplier
                edit_window = tk.Toplevel(window)
                edit_window.title(self.translate_text('Edit Supplier', target_language=self.target_language))

                # Create labels and entry fields
                tk.Label(
                    edit_window, 
                    text=self.translate_text('Name:', target_language=self.target_language)
                    ).grid(row=0, column=0, padx=5, pady=5)
                name_entry = ctk.CTkEntry(edit_window)
                name_entry.insert(0, supplier_data[1])
                name_entry.grid(row=0, column=1, padx=5, pady=5)

                tk.Label(edit_window, text=self.translate_text('Contact:', target_language=self.target_language)).grid(row=1, column=0, padx=5, pady=5)
                contact_entry = ctk.CTkEntry(edit_window)
                contact_entry.insert(0, supplier_data[2])
                contact_entry.grid(row=1, column=1, padx=5, pady=5)

                tk.Label(edit_window, text=self.translate_text('Email:', target_language=self.target_language)).grid(row=2, column=0, padx=5, pady=5)
                email_entry = ctk.CTkEntry(edit_window)
                email_entry.insert(0, supplier_data[3])
                email_entry.grid(row=2, column=1, padx=5, pady=5)

                # Function to update supplier data
                def update_supplier():
                    new_name = name_entry.get()
                    new_contact = contact_entry.get()
                    new_email = email_entry.get()

                    # Validate new contact and email
                    if not self.validate_contact(new_contact):
                        messagebox.showerror(
                            self.translate_text('Error', target_language=self.target_language),
                            self.translate_text('Invalid contact number. Please enter a 10-digit number in xxx-xxx-xxxx format.', target_language=self.target_language)
                        )
                        return

                    if not self.validate_email(new_email):
                        messagebox.showerror(
                            self.translate_text('Error', target_language=self.target_language),
                            self.translate_text('Invalid email address. Please enter a valid email address.', target_language=self.target_language)
                        )
                        return

                    try:
                        # Update the supplier field in the database 
                        cursor = self.conn.cursor()
                        cursor.execute("UPDATE suppliers SET name = %s, contact_information = %s, email = %s WHERE id = %s", (new_name, new_contact, new_email, supplier_id))
                        self.conn.commit()
                        messagebox.showinfo(
                            self.translate_text('Success', target_language=self.target_language),
                            self.translate_text('Supplier updated successfully.', target_language=self.target_language)
                        )
                        # Update the Treeview with new data
                        tree.item(selected_item, values=(new_name, new_contact, new_email))
                        edit_window.destroy()
                    except Exception as e:
                        messagebox.showerror(
                            self.translate_text('Error', target_language=self.target_language),
                            self.translate_text(f'Failed to update supplier: {e}', target_language=self.target_language)
                        )
                # Create update button
                update_button = ctk.CTkButton(
                    edit_window, 
                    text=self.translate_text('Update', target_language=self.target_language), 
                    command=update_supplier)
                update_button.grid(row=3, columnspan=2, padx=5, pady=5)

            def delete_supplier():
                selected_item = tree.selection()
                if not selected_item:
                    messagebox.showinfo(
                        self.translate_text('Select Supplier', target_language=self.target_language), 
                        self.translate_text('Please select a supplier to delete', target_language=self.target_language)
                    )
                    return

                supplier_id = tree.item(selected_item, "text")

                confirmation = messagebox.askyesno(
                    self.translate_text('Confirm Deletion', target_language=self.target_language), 
                    self.translate_text('Are you sure you want to delete this supplier? ', 
                                        target_language=self.target_language)
                )
                if confirmation:
                    try:
                        cursor = self.conn.cursor()
                        select_query = "SELECT id FROM products WHERE supplier_id = %s"
                        cursor.execute(select_query, (supplier_id,))
                        product_ids = [row[0] for row in cursor.fetchall()]

                        if product_ids:

                        # Delete transactions associated with the selected products
                            delete_transactions_query = "DELETE FROM transactions WHERE product_id IN (%s)"
                            in_values = ",".join(["%s"] * len(product_ids))
                            cursor.execute(delete_transactions_query % in_values, tuple(product_ids))

                            # Delete all products associated with the selected supplier
                            delete_products_query = "DELETE FROM products WHERE supplier_id = %s"
                            cursor.execute(delete_products_query, (supplier_id,))

                        # Delete the supplier
                        delete_supplier_query = "DELETE FROM suppliers WHERE id = %s"
                        cursor.execute(delete_supplier_query, (supplier_id,))

                        self.conn.commit()
                        cursor.close()

                        messagebox.showinfo(
                            self.translate_text('Success', target_language=self.target_language), 
                            self.translate_text('Supplier and associated products deleted successfully.', 
                                                target_language=self.target_language)
                        )
                        tree.delete(selected_item)
                    except Exception as e:
                        messagebox.showerror(
                            self.translate_text('Error', target_language=self.target_language), 
                            self.translate_text(f'Failed to delete supplier: {e}', 
                                                target_language=self.target_language)
                        )
            # Pack the Treeview widget
            tree.pack(fill="both", expand=True)

            if self.logged_in_role == "Admin":
                edit_button = ctk.CTkButton(window, text=self.translate_text('Edit', target_language=self.target_language), command=edit_supplier)
                edit_button.pack( padx=5, pady=5)
                delete_button = ctk.CTkButton(window, text=self.translate_text('Delete', target_language=self.target_language), command=delete_supplier)
                delete_button.pack(padx=5, pady=5)
            
        except Exception as e:
            messagebox.showerror(self.translate_text('Error', target_language=self.target_language), self.translate_text(f'An error occurred while retrieving the suppliers list: {e}', target_language=self.target_language))
        finally:
            cursor.close()

    
    def clear_frame(self, frame):
        try:
            # Destroys the frame 
            for widget in frame.winfo_children():
                widget.destroy()
        except tk.TclError as e:
            print(f"Error clearing frame: {e}")


def main():
    root = ctk.CTk()
    app = InventoryManagementSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()
