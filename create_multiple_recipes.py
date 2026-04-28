#!/usr/bin/env python
"""Create multiple test recipes"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.recipes.models import Recette, TypeRecette, CategorieRecette

User = get_user_model()
admin = User.objects.filter(is_superuser=True).first()

if admin:
    print(f"✅ Admin trouvé: {admin.username}")
    
    # Get or create types
    t_entree, _ = TypeRecette.objects.get_or_create(nom='Entrée', defaults={'icone': '🥗', 'ordre': 1})
    t_dessert, _ = TypeRecette.objects.get_or_create(nom='Dessert', defaults={'icone': '🍰', 'ordre': 3})
    
    # Get or create categories
    c_francaise, _ = CategorieRecette.objects.get_or_create(nom='Française', defaults={'description': 'Cuisine française', 'couleur': '#1976d2'})
    c_vegan, _ = CategorieRecette.objects.get_or_create(nom='Vegan', defaults={'description': 'Recettes végan', 'couleur': '#388e3c'})
    
    # Recipe 1
    r1, created = Recette.objects.get_or_create(
        auteur=admin, titre='Salade César Gourmande',
        defaults={
            'description_courte': 'Une salade fraîche et savourense avec parmesan et croûtons dorés',
            'ingredients': 'Laitue romaine\nParmesan\nCroûtons\nOeufs\nBacon\nSauce César',
            'etapes': 'Laver et découper la laitue\nPréparer les croûtons\nMélanger avec la sauce\nGarnir de parmesan',
            'temps_preparation': 15, 'temps_cuisson': 5, 'difficulte': 'facile', 'cout': 'moyen',
            'nb_personnes': 4, 'est_publique': True
        }
    )
    if created:
        r1.types.add(t_entree)
        r1.categories.add(c_francaise)
        print("✅ Salade César créée")
    
    # Recipe 2
    r2, created = Recette.objects.get_or_create(
        auteur=admin, titre='Brownie Chocolat Fondant',
        defaults={
            'description_courte': 'Un brownie riche et moelleux !',
            'ingredients': '200g chocolat noir\n150g beurre\n3 oeufs\n200g sucre\n100g farine',
            'etapes': 'Faire fondre le chocolat\nMélanger les oeufs et sucre\nCombiner\nCuire 25-30 min',
            'temps_preparation': 15, 'temps_cuisson': 30, 'difficulte': 'moyen', 'cout': 'moyen',
            'nb_personnes': 8, 'est_publique': True
        }
    )
    if created:
        r2.types.add(t_dessert)
        r2.categories.add(c_francaise)
        print("✅ Brownie créé")
    
    # Recipe 3
    r3, created = Recette.objects.get_or_create(
        auteur=admin, titre='Smoothie Tropical Vegan',
        defaults={
            'description_courte': 'Un smoothie fruité et protéiné, 100% végétal',
            'ingredients': 'Banane\nMangue\nCoco râpée\nLait de coco\nGraines de chia',
            'etapes': 'Couper les fruits\nMélanger tous les ingrédients\nMixer 1 minute\nServir',
            'temps_preparation': 5, 'temps_cuisson': 0, 'difficulte': 'facile', 'cout': 'bon_marche',
            'nb_personnes': 2, 'est_publique': True
        }
    )
    if created:
        r3.types.add(t_entree)
        r3.categories.add(c_vegan)
        print("✅ Smoothie Vegan créé")
    
    # Total count
    total = Recette.objects.filter(est_publique=True).count()
    print(f"\n📊 Total recettes publiques: {total}")
    print(f"👨‍🍳 Auteur de toutes les recettes: {admin.username}")
else:
    print("❌ Aucun admin trouvé")
