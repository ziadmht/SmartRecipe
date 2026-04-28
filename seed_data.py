import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from apps.recipes.models import TypeRecette, CategorieRecette
from apps.premium.models import Regime

def seed_data():
    print("Insertion des données initiales...")
    
    # Types de recettes
    types = ['Entrée', 'Plat principal', 'Dessert', 'Boisson', 'Apéritif', 'Sauce', 'Accompagnement']
    for i, t in enumerate(types):
        TypeRecette.objects.get_or_create(nom=t, defaults={'ordre': i})
    
    # Catégories
    categories = ['Végétarien', 'Vegan', 'Sans gluten', 'Sans lactose', 'Faible en calories', 'Riche en protéines']
    for c in categories:
        CategorieRecette.objects.get_or_create(nom=c)
    
    # Régimes
    regimes_data = [
        ('Diabétique', 'Régime pauvre en sucres rapides', 'sucre, miel, sirop, confiture, soda'),
        ('Hypertendu', 'Régime pauvre en sel', 'sel, sauce soja, bouillon cube, charcuterie'),
        ('Sans gluten', 'Pour les personnes cœliaques', 'blé, orge, seigle, farine de blé, pâtes'),
        ('Allergie arachides', 'Exclusion totale des arachides', 'cacahuète, arachide, beurre de cacahuète, huile d\'arachide'),
    ]
    for nom, desc, exclus in regimes_data:
        Regime.objects.get_or_create(nom=nom, defaults={'description': desc, 'ingredients_a_eviter': exclus})

    print("✅ Données initiales créées avec succès !")

if __name__ == '__main__':
    seed_data()
