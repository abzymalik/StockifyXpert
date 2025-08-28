Installation

    Install Python 3.x: Go to python.org and download Python 3.x version. Follow the installation instructions to complete the installation process.

    Install Required Packages: Open your command line interface (CLI) and run the following command to install the necessary Python packages:

    bash

    pip install mysql-connector-python customtkinter googletrans

    Set up XAMPP Server: Download and install XAMPP server from apachefriends.org according to your operating system. Follow the installation instructions provided by the installer.

Usage

    Navigate to Project Directory: Open your command line interface (CLI) and change the directory to where the project is located using the cd command:

    bash

cd path/to/stockify

Start XAMPP Server: Open the XAMPP Control Panel and start the Apache and MySQL modules. This will allow the application to connect to the MySQL database.

Run the Application: In your command line interface (CLI), run the following command to start the application:

bash

python main.py

Configure Database Connection: Open the database.py file located in the project directory using a text editor. Update the DATABASE_CONFIG dictionary with your database connection details:

python

    # database.py

    DATABASE_CONFIG = {
        'host': 'your_database_host',
        'user': 'your_database_user',
        'password': 'your_database_password',
        'database': 'inventory_management'
    }

    Replace 'your_database_host', 'your_database_user', and 'your_database_password' with your MySQL database host, username, and password respectively.


