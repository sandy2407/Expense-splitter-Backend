import mysql.connector

def get_db():
        db = mysql.connector.connect(
                host="localhost",
                user="root",
                database="expense_splitter",
                port=3306
            )
        return db
