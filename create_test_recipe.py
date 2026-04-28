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
    t_entree, _ = TypeRecette.objects.get_or_create(
        nom='Entrée', 
        defaults={'icone': '🥗', 'ordre': 1}
    )
    c_sante, _ = CategorieRecette.objects.get_or_create(
        nom='Santé', 
        defaults={'description': 'Recettes saines', 'couleur': '#2e7d32'}
    )
    
    # Création de la recette
    recette, created = Recette.objects.get_or_create(
        auteur=admin, 
        titre='Salade César Healthy', 
        defaults={
            'description_courte': 'Une version allégée mais gourmande de la célèbre salade.',
            'ingredients': 'Laitue romaine\nBlanc de poulet grillé\nCroûtons complets\nSauce yaourt ail & herbes\nParmesan râpé',
            'etapes': 'Laver et couper la laitue.\nGriller le poulet et le couper en dés.\nPréparer la sauce avec le yaourt.\nMélanger le tout et ajouter le parmesan.',
            'temps_preparation': 15,
            'temps_cuisson': 10,
            'difficulte': 'facile',
            'cout': 'bon_marche',
            'nb_personnes': 2,
            'est_publique': True
        }
    )
    
    if created:
        recette.types.add(t_entree)
        recette.categories.add(c_sante)
        print(f'SUCCÈS: Recette "Salade César Healthy" créée pour l\'utilisateur "{admin.username}".')
    else:
        print('INFO: La recette existe déjà.')
