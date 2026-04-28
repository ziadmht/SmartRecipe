import os
import django
from django.conf import settings
from django.db import connection

# Configuration de l'environnement Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

def drop_all_tables():
    with connection.cursor() as cursor:
        # Désactiver les contraintes de clés étrangères pour pouvoir supprimer les tables
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        
        # Récupérer la liste de toutes les tables
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            print(f"Suppression de la table : {table_name}")
            cursor.execute(f"DROP TABLE IF EXISTS `{table_name}`;")
        
        # Réactiver les contraintes
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        print("Base de données vidée avec succès !")

if __name__ == "__main__":
    drop_all_tables()
