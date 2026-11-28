"""SQLite file implementation."""

import sqlite3

connection = sqlite3.connect("database/database.db")
cursor = connection.cursor()

...
