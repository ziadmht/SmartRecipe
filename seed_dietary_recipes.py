import os
import django
from django.core.files import File
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from apps.recipes.models import Recette, TypeRecette, CategorieRecette
from apps.premium.models import Regime
from apps.accounts.models import User

def seed_recipes():
    # 1. Get or create a chef
    chef, _ = User.objects.get_or_create(
        username='chef_test',
        defaults={'email': 'chef@test.com', 'is_chef': True, 'is_premium': True}
    )
    if _:
        chef.set_password('pass123')
        chef.save()

    # 2. Get regimes
    regime_gluten = Regime.objects.get(nom='Sans Gluten')
    regime_vegan = Regime.objects.get(nom='Végétalien')
    regime_diabetique = Regime.objects.get(nom='Diabétique')

    # 3. Get or create categories/types
    cat_sante = CategorieRecette.objects.filter(nom='Santé & Bien-être').first()
    if not cat_sante:
        cat_sante = CategorieRecette.objects.create(nom='Santé & Bien-être')
        
    type_plat = TypeRecette.objects.filter(nom='Plat Principal').first()
    if not type_plat:
        type_plat = TypeRecette.objects.create(nom='Plat Principal', icone='🍲')

    # Define recipes to create
    recipes_data = [
        {
            'titre': 'Salade de Quinoa aux Légumes Croquants',
            'description': 'Une salade rafraîchissante et naturellement sans gluten.',
            'ingredients': 'Quinoa, Concombre, Tomates, Persil, Citron, Huile d\'olive',
            'etapes': '1. Cuire le quinoa.\n2. Couper les légumes.\n3. Mélanger et assaisonner.',
            'regime': regime_gluten,
            'image_name': 'salade_grecque.jpg',
            'niveau': 'public'
        },
        {
            'titre': 'Dahl de Lentilles Corail au Coco',
            'description': 'Un plat vegan onctueux et riche en protéines végétales.',
            'ingredients': 'Lentilles corail, Lait de coco, Curcuma, Gingembre, Oignon',
            'etapes': '1. Faire revenir les oignons.\n2. Ajouter les épices et les lentilles.\n3. Verser le lait de coco et laisser mijoter.',
            'regime': regime_vegan,
            'image_name': 'risotto.jpg',
            'niveau': 'sante'
        },
        {
            'titre': 'Filet de Poisson Vapeur et Épinards',
            'description': 'Index glycémique bas, idéal pour l\'équilibre glycémique.',
            'ingredients': 'Filet de cabillaud, Épinards frais, Citron, Baies roses',
            'etapes': '1. Cuire le poisson à la vapeur.\n2. Faire sauter les épinards.\n3. Dresser avec un filet de citron.',
            'regime': regime_diabetique,
            'image_name': 'ratatouille.jpg',
            'niveau': 'vip'
        }
    ]

    for data in recipes_data:
        recette, created = Recette.objects.get_or_create(
            titre=data['titre'],
            defaults={
                'auteur': chef,
                'description_courte': data['description'],
                'ingredients': data['ingredients'],
                'etapes': data['etapes'],
                'temps_preparation': 15,
                'temps_cuisson': 20,
                'difficulte': 'facile',
                'cout': 'bon_marche',
                'nb_personnes': 2,
                'niveau_requis': data['niveau']
            }
        )
        
        if created:
            recette.regimes_compatibles.add(data['regime'])
            recette.categories.add(cat_sante)
            recette.types.add(type_plat)
            
            # Attach image if exists
            img_path = os.path.join(settings.BASE_DIR, '..', 'media', 'recettes', data['image_name'])
            if os.path.exists(img_path):
                with open(img_path, 'rb') as f:
                    recette.image.save(data['image_name'], File(f), save=True)
            
            print(f"✅ Créée : {recette.titre} ({data['regime'].nom})")
        else:
            print(f"🟡 Existe déjà : {recette.titre}")

if __name__ == '__main__':
    seed_recipes()
