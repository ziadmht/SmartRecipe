import os
import django
import sys
import urllib.request
from django.core.files import File

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from apps.recipes.models import Recette

def fix_houmous():
    print("🛠️ Correction de la photo du Houmous...")
    try:
        # On cible le Houmous qui n'a pas d'image
        houmous = Recette.objects.get(titre="Houmous Crémeux Libanais")
        
        # Nouveau lien Unsplash Source direct
        url = "https://source.unsplash.com/800x600/?hummus,food"
        filename = "houmous_fix.jpg"
        temp_path = os.path.join("media", "recettes", filename)
        
        # Téléchargement
        print(f"📥 Téléchargement de l'image de secours...")
        urllib.request.urlretrieve(url, temp_path)
        
        # Mise à jour de la recette
        with open(temp_path, 'rb') as f:
            houmous.image.save(filename, File(f), save=True)
        
        print("✅ Houmous mis à jour avec succès !")
        
    except Exception as e:
        print(f"❌ Erreur lors de la correction : {e}")

if __name__ == "__main__":
    fix_houmous()
