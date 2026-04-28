import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.recipes.models import Recette, TypeRecette, CategorieRecette

User = get_user_model()
admin = User.objects.filter(is_superuser=True).first()

if not admin:
    print('ERREUR: Aucun administrateur trouvé.')
else:
    # Création des classifications
    t_plat, _ = TypeRecette.objects.get_or_create(
        nom='Plat Principal', 
        defaults={'icone': '🍝', 'ordre': 2}
    )
    c_italien, _ = CategorieRecette.objects.get_or_create(
        nom='Italien', 
        defaults={'description': 'Spécialités italiennes', 'couleur': '#d32f2f'}
    )
    
    # Création de la recette complexe
    recette, created = Recette.objects.get_or_create(
        auteur=admin, 
        titre='Pâtes Fraîches Carbonara (Traditionnelle)', 
        defaults={
            'description_courte': 'La vraie recette romaine avec des pâtes faites maison et sans crème ! Un défi technique.',
            'ingredients': '300g de farine de blé dur\n3 oeufs frais\n150g de Guanciale ou Pancetta\n4 jaunes d\'oeufs\n100g de Pecorino Romano\nPoivre noir du moulin',
            'etapes': 'Préparer la pâte : mélanger farine et oeufs, pétrir 10min, reposer 30min.\nÉtirer la pâte finement et découper en tagliatelles.\nFaire revenir le guanciale jusqu\'à ce qu\'il soit croustillant.\nMélanger les jaunes et le fromage dans un bol.\nCuire les pâtes 2min, les jeter dans la poêle (feu éteint !).\nAjouter le mélange oeuf/fromage et un peu d\'eau de cuisson pour créer l\'émulsion.',
            'temps_preparation': 45,
            'temps_cuisson': 5,
            'difficulte': 'difficile',
            'cout': 'moyen',
            'nb_personnes': 3,
            'est_publique': True
        }
    )
    
    if created:
        recette.types.add(t_plat)
        recette.categories.add(c_italien)
        print(f'SUCCÈS: Recette "Pâtes Fraîches Carbonara" créée pour l\'utilisateur "{admin.username}".')
    else:
        print('INFO: La recette existe déjà.')
