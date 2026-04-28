#!/usr/bin/env python
"""
Script pour créer une recette de test avec photo et vidéo YouTube
"""
import os
import django
from django.core.files.base import ContentFile
from PIL import Image
from io import BytesIO

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.recipes.models import Recette, TypeRecette, CategorieRecette

User = get_user_model()
admin = User.objects.filter(is_superuser=True).first()

if not admin:
    print('❌ ERREUR: Aucun administrateur trouvé.')
else:
    print(f'✅ Administrateur trouvé: {admin.username}')
    
    # Création des classifications
    t_plat, _ = TypeRecette.objects.get_or_create(
        nom='Plat Principal', 
        defaults={'icone': '🍝', 'ordre': 2}
    )
    c_italien, _ = CategorieRecette.objects.get_or_create(
        nom='Italien', 
        defaults={'description': 'Spécialités italiennes', 'couleur': '#d32f2f'}
    )
    
    print(f'✅ Type: {t_plat.nom}')
    print(f'✅ Catégorie: {c_italien.nom}')
    
    # Génération d'une image de test
    img = Image.new('RGB', (600, 400), color=(200, 50, 50))
    img_io = BytesIO()
    img.save(img_io, format='JPEG')
    img_io.seek(0)
    
    # Création de la recette
    recette_data = {
        'auteur': admin,
        'titre': '🍝 Pâtes Carbonara Authentique',
        'description_courte': 'La vraie recette romaine avec des pâtes fraîches et sans crème ! Un défi technique mais tellement bon.',
        'ingredients': '300g de pâtes fraîches\n150g de Guanciale ou Pancetta de qualité\n4 jaunes d\'oeufs frais\n100g de Pecorino Romano râpé\nPoivre noir du moulin\nSel',
        'etapes': 'Faire revenir le guanciale ou la pancetta jusqu\'à ce qu\'il soit croustillant (environ 5-7 minutes).\nCuire les pâtes al dente dans une eau bien salée (environ 10-12 minutes).\nMélanger les jaunes d\'oeufs avec le Pecorino Romano râpé et le poivre noir dans un bol.\nÉgoutter les pâtes (réserver 1 tasse d\'eau de cuisson).\nVerser les pâtes chaudes dans la poêle avec le guanciale (feu éteint !!).\nAjouter rapidement le mélange oeuf/fromage en remuant énergiquement.\nAjouter petit à petit l\'eau de cuisson pour créer une belle émulsion crémeuse.\nServir immédiatement avec plus de poivre et de fromage.',
        'temps_preparation': 15,
        'temps_cuisson': 12,
        'difficulte': 'moyen',
        'cout': 'moyen',
        'nb_personnes': 4,
        'est_publique': True,
        'video_url': 'https://www.youtube.com/watch?v=3AAdKl1UYZs',  # Vidéo de cuisine populaire
        'niveau_requis': 'public'
    }
    
    recette, created = Recette.objects.update_or_create(
        auteur=admin,
        titre=recette_data['titre'],
        defaults=recette_data
    )
    
    # Ajout de l'image
    recette.image.save(
        'carbonara_test.jpg',
        ContentFile(img_io.getvalue()),
        save=True
    )
    
    # Ajout des relations
    recette.types.add(t_plat)
    recette.categories.add(c_italien)
    
    if created:
        print(f'\n✅ SUCCÈS: Recette créée!')
    else:
        print(f'\n✅ MISE À JOUR: Recette existante mise à jour!')
    
    print(f'📋 Titre: {recette.titre}')
    print(f'👨‍🍳 Auteur: {recette.auteur.username}')
    print(f'📸 Photo: {recette.image.name}')
    print(f'🎥 Vidéo: {recette.video_url}')
    print(f'⏱️  Préparation: {recette.temps_preparation}min | Cuisson: {recette.temps_cuisson}min')
    print(f'🔗 URL: http://localhost:8000/recettes/{recette.id}/')
