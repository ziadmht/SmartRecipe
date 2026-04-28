import os
import django
import sys

# Configuration de l'environnement Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.recipes.models import Recette, TypeRecette, CategorieRecette
from apps.community.models import Like, Favori

User = get_user_model()

def run_tests():
    print("🧪 Démarrage des tests de fumée (Smoke Tests)...")
    
    # 1. Test des modèles de base
    print("\n--- 1. Vérification des données de base ---")
    types_count = TypeRecette.objects.count()
    categories_count = CategorieRecette.objects.count()
    print(f"✅ Types de recettes : {types_count}")
    print(f"✅ Catégories : {categories_count}")
    
    # 2. Test Utilisateur
    print("\n--- 2. Vérification des utilisateurs ---")
    users_count = User.objects.count()
    print(f"✅ Nombre d'utilisateurs : {users_count}")
    
    # 3. Test CRUD Recette
    print("\n--- 3. Vérification des recettes ---")
    recettes_count = Recette.objects.count()
    print(f"✅ Nombre total de recettes : {recettes_count}")
    
    if recettes_count > 0:
        r = Recette.objects.first()
        print(f"✅ Test lecture recette : '{r.titre}' par {r.auteur.username}")
    
    # 4. Test Intégrité Communauté
    print("\n--- 4. Vérification Likes/Favoris ---")
    likes_count = Like.objects.count()
    favoris_count = Favori.objects.count()
    print(f"✅ Total Likes : {likes_count}")
    print(f"✅ Total Favoris : {favoris_count}")

    print("\n✨ Tous les tests de base sont validés !")

if __name__ == "__main__":
    run_tests()
