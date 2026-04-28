import os
import django
from django.contrib.auth import get_user_model

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartrecipe.settings')
django.setup()

User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@email.com', 'admin123')
    print("Superutilisateur 'admin' créé avec succès ! (Mot de passe: admin123)")
else:
    print("Le superutilisateur 'admin' existe déjà.")
