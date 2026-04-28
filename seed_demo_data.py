import os
import django
import sys
import urllib.request
from django.core.files import File

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.recipes.models import Recette, TypeRecette, CategorieRecette
from apps.premium.models import Regime

User = get_user_model()

def download_image(url, filename):
    """Télécharge une image de Unsplash pour les démos"""
    try:
        temp_path = os.path.join("media", "recettes", filename)
        if not os.path.exists(os.path.dirname(temp_path)):
            os.makedirs(os.path.dirname(temp_path))
        
        print(f"📥 Téléchargement de l'image : {filename}...")
        urllib.request.urlretrieve(url, temp_path)
        return temp_path
    except Exception as e:
        print(f"❌ Erreur lors du téléchargement : {e}")
        return None

def seed_data():
    print("🚀 Début du remplissage des données de démonstration...")

    # 1. Création des Utilisateurs de Test
    def create_user(username, email, bio, is_premium=False, regimes_list=None):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'bio': bio,
                'is_premium': is_premium
            }
        )
        if created:
            user.set_password("pass1234")
            user.save()
            if regimes_list:
                for r_nom in regimes_list:
                    regime = Regime.objects.filter(nom=r_nom).first()
                    if regime: user.regimes.add(regime)
            print(f"👤 Utilisateur créé : {username}")
        return user

    # 2. Enrichissement des Types
    types_data = [
        ('Entrée', '🥗', 1), ('Plat Principal', '🍝', 2), ('Dessert', '🍰', 3),
        ('Boisson', '🥤', 4), ('Petit Déjeuner', '🥞', 5), ('Collation', '🍎', 6),
        ('Accompagnement', '🍟', 7)
    ]
    for nom, icone, ordre in types_data:
        TypeRecette.objects.get_or_create(nom=nom, defaults={'icone': icone, 'ordre': ordre})

    # 3. Enrichissement des Catégories
    cats_data = [
        ('Santé', '#2e7d32'), ('Italien', '#ce2b37'), ('Français', '#002395'),
        ('Asiatique', '#ffcc00'), ('Végétarien', '#4caf50'), ('Rapide', '#f44336')
    ]
    for nom, couleur in cats_data:
        CategorieRecette.objects.get_or_create(nom=nom, defaults={'couleur': couleur})

    # 4. Régimes
    regimes_data = [
        ('Diabétique', 'Faible index glycémique'),
        ('Hypertendu', 'Sans sel ajouté'),
        ('Sans Gluten', 'Pour les intolérants au gluten'),
        ('Végétalien', '100% origine végétale')
    ]
    for nom, desc in regimes_data:
        Regime.objects.get_or_create(nom=nom, defaults={'description': desc})

    # Création des utilisateurs après les régimes
    chef_mario = create_user("chef_mario", "mario@example.com", "Passionné de cuisine italienne traditionnelle.", False)
    sante_passion = create_user("sante_passion", "sante@example.com", "Spécialiste de la nutrition et du bien-être.", True, ["Diabétique", "Sans Gluten"])
    user_test = create_user("user_test", "test@example.com", "Débutant qui cherche des recettes simples.", False)
    admin = User.objects.filter(is_superuser=True).first()

    # 5. Les 12 Recettes de Démo réparties
    recettes_list = [
        {
            "titre": "Salade Grecque Fraîcheur", "auteur": sante_passion,
            "desc": "Une salade croquante et saine parfaite pour l'été.",
            "ing": "Tomates\nConcombres\nFeta\nOlives\nHuile d'olive",
            "steps": "1. Couper les légumes.\n2. Ajouter la feta.\n3. Assaisonner avec l'huile.",
            "type": "Entrée", "cat": "Santé", "img_url": "https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?w=800",
            "img_name": "salade_grecque.jpg", "time": 15, "diff": "facile"
        },
        {
            "titre": "Burger Gourmand Maison", "auteur": user_test,
            "desc": "Un vrai burger avec des produits frais.",
            "ing": "Pain burger\nSteak haché\nCheddar\nOignons caramélisés",
            "steps": "1. Griller le steak.\n2. Toaster le pain.\n3. Assembler le burger.",
            "type": "Plat Principal", "cat": "Rapide", "img_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800",
            "img_name": "burger.jpg", "time": 25, "diff": "moyen"
        },
        {
            "titre": "Pad Thaï Végétarien", "auteur": sante_passion,
            "desc": "Le classique thaïlandais revisité.",
            "ing": "Nouilles de riz\nTofu\nCacahuètes\nGermes de soja",
            "steps": "1. Sauter le tofu.\n2. Cuire les nouilles.\n3. Mélanger avec la sauce tamarin.",
            "type": "Plat Principal", "cat": "Asiatique", "img_url": "https://images.unsplash.com/photo-1559339352-11d035aa65de?w=800",
            "img_name": "pad_thai.jpg", "time": 30, "diff": "moyen"
        },
        {
            "titre": "Moelleux au Chocolat", "auteur": chef_mario,
            "desc": "Un dessert irrésistible au cœur fondant.",
            "ing": "Chocolat noir\nBeurre\nŒufs\nFarine",
            "steps": "1. Fondre le chocolat.\n2. Mélanger les ingrédients.\n3. Cuire 10 min à 180°C.",
            "type": "Dessert", "cat": "Français", "img_url": "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?w=800",
            "img_name": "moelleux.jpg", "time": 20, "diff": "facile"
        },
        {
            "titre": "Smoothie Bowl Vitaminé", "auteur": sante_passion,
            "desc": "Commencez la journée avec plein d'énergie.",
            "ing": "Banane\nBaies surgelées\nLait d'amande\nGranola",
            "steps": "1. Mixer les fruits.\n2. Verser dans un bol.\n3. Décorer avec du granola.",
            "type": "Petit Déjeuner", "cat": "Santé", "img_url": "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?w=800",
            "img_name": "smoothie.jpg", "time": 10, "diff": "facile"
        },
        {
            "titre": "Lasagnes à la Bolognaise", "auteur": chef_mario,
            "desc": "Le secret d'une sauce mijotée longtemps.",
            "ing": "Pâtes à lasagnes\nViande hachée\nTomates pelées\nBéchamel",
            "steps": "1. Préparer la sauce.\n2. Superposer les couches.\n3. Enfourner 45 min.",
            "type": "Plat Principal", "cat": "Italien", "img_url": "https://images.unsplash.com/photo-1574894709920-11b28e7367e3?w=800",
            "img_name": "lasagnes.jpg", "time": 90, "diff": "difficile"
        },
        {
            "titre": "Sushis Saumon & Avocat", "auteur": admin,
            "desc": "Apprenez à rouler vos propres sushis.",
            "ing": "Riz à sushi\nSaumon frais\nAvocat\nFeuilles de Nori",
            "steps": "1. Cuire le riz.\n2. Découper le poisson.\n3. Rouler avec les feuilles de nori.",
            "type": "Plat Principal", "cat": "Asiatique", "img_url": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=800",
            "img_name": "sushis.jpg", "time": 60, "diff": "difficile"
        },
        {
            "titre": "Houmous Crémeux Libanais", "auteur": sante_passion,
            "desc": "Le mezzé incontournable à partager.",
            "ing": "Pois chiches\nTahini\nJus de citron\nAil",
            "steps": "1. Mixer les pois chiches.\n2. Ajouter le tahini et le citron.\n3. Mixer jusqu'à onctuosité.",
            "type": "Entrée", "cat": "Santé", "img_url": "https://images.unsplash.com/photo-1577906030551-8b9dfc33256a?w=800",
            "img_name": "houmous.jpg", "time": 15, "diff": "facile"
        },
        {
            "titre": "Ratatouille Traditionnelle", "auteur": chef_mario,
            "desc": "Les bons légumes du soleil mijotés.",
            "ing": "Aubergines\nCourgettes\nPoivrons\nTomates",
            "steps": "1. Faire revenir chaque légume.\n2. Mélanger et laisser mijoter.\n3. Servir chaud ou froid.",
            "type": "Accompagnement", "cat": "Français", "img_url": "https://images.unsplash.com/photo-1572453800999-e8d2d1589b7c?w=800",
            "img_name": "ratatouille.jpg", "time": 50, "diff": "moyen"
        },
        {
            "titre": "Pizza Margherita", "auteur": chef_mario,
            "desc": "La simplicité à l'italienne : basilic, tomate, mozzarella.",
            "ing": "Pâte à pizza\nSauce tomate\nMozzarella di bufala\nBasilic",
            "steps": "1. Étaler la pâte.\n2. Garnir.\n3. Cuire à haute température.",
            "type": "Plat Principal", "cat": "Italien", "img_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=800",
            "img_name": "pizza.jpg", "time": 20, "diff": "moyen"
        },
        {
            "titre": "Risotto aux Champignons", "auteur": chef_mario,
            "desc": "Un plat réconfortant et crémeux.",
            "ing": "Riz Arborio\nBouillon de légumes\nChampignons de Paris\nParmesan",
            "steps": "1. Faire nacrer le riz.\n2. Ajouter le bouillon louche après louche.\n3. Ajouter le parmesan.",
            "type": "Plat Principal", "cat": "Italien", "img_url": "https://images.unsplash.com/photo-1476124369491-e7addf5db371?w=800",
            "img_name": "risotto.jpg", "time": 40, "diff": "moyen"
        },
        {
            "titre": "Tarte au Citron Meringuée", "auteur": admin,
            "desc": "L'équilibre parfait entre acide et sucré.",
            "ing": "Pâte sablée\nCitrons\nSucre\nBlancs d'œufs",
            "steps": "1. Cuire la pâte.\n2. Préparer la crème au citron.\n3. Monter la meringue et dorer au four.",
            "type": "Dessert", "cat": "Français", "img_url": "https://images.unsplash.com/photo-1519915028121-7d3463d20b13?w=800",
            "img_name": "tarte_citron.jpg", "time": 60, "diff": "difficile"
        }
    ]

    for data in recettes_list:
        if not Recette.objects.filter(titre=data["titre"]).exists():
            print(f"🍳 Création de : {data['titre']}...")
            
            # Téléchargement image
            img_path = download_image(data["img_url"], data["img_name"])
            
            # Création instance
            recette = Recette.objects.create(
                auteur=data["auteur"] if data["auteur"] else admin,
                titre=data["titre"],
                description_courte=data["desc"],
                ingredients=data["ing"],
                etapes=data["steps"],
                temps_preparation=data["time"],
                temps_cuisson=0,
                difficulte=data["diff"],
                est_publique=True
            )
            
            # Liens ManyToMany
            recette.types.add(TypeRecette.objects.get(nom=data["type"]))
            recette.categories.add(CategorieRecette.objects.get(nom=data["cat"]))
            
            # Enregistrement photo
            if img_path and os.path.exists(img_path):
                with open(img_path, 'rb') as f:
                    recette.image.save(data["img_name"], File(f), save=True)
            
            recette.save()

    print("\n✨ Données de démonstration chargées avec succès !")

if __name__ == "__main__":
    seed_data()
