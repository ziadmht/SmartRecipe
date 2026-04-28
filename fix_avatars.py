import os
import urllib.request
import django
import sys

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

from apps.accounts.models import User

def download_avatars():
    avatar_dir = os.path.join('media', 'avatars')
    if not os.path.exists(avatar_dir):
        os.makedirs(avatar_dir)

    chefs = [
        ('chef_mario', 'https://images.unsplash.com/photo-1583394293214-28ded15ee548?w=400'),
        ('sante_passion', 'https://images.unsplash.com/photo-1559839734-2b71f1e3c770?w=400'),
        ('user_test', 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400')
    ]

    for username, url in chefs:
        try:
            filename = f"{username}.jpg"
            filepath = os.path.join(avatar_dir, filename)
            print(f"📥 Téléchargement de l'avatar pour {username}...")
            
            # Utilisation d'un User-Agent pour éviter le blocage Unsplash
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(filepath, 'wb') as out_file:
                out_file.write(response.read())
            
            # Mise à jour de l'utilisateur
            user = User.objects.get(username=username)
            user.avatar = f"avatars/{filename}"
            user.save()
            print(f"✅ {username} mis à jour.")
        except Exception as e:
            print(f"❌ Erreur pour {username} : {e}")

if __name__ == "__main__":
    download_avatars()
