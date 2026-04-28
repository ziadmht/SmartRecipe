from django.db import models
from django.conf import settings

class TypeRecette(models.Model):
    """
    Représente le type de service d'une recette (ex: Entrée, Plat Principal, Dessert).
    L'icône permet un affichage visuel intuitif dans les menus de navigation.
    """
    nom = models.CharField(max_length=50, unique=True, verbose_name="Type de recette")
    ordre = models.IntegerField(default=0, verbose_name="Ordre d'affichage")
    icone = models.CharField(max_length=50, blank=True, default="🍽️", verbose_name="Émoji/Icone")
    
    class Meta:
        verbose_name = "Type de recette"
        verbose_name_plural = "Types de recettes"
        ordering = ['ordre']
    
    def __str__(self):
        return f"{self.icone} {self.nom}"

class CategorieRecette(models.Model):
    """
    Permet de classer les recettes par thématique culinaire ou régime (ex: Italien, Santé).
    La couleur est utilisée pour générer des badges CSS dynamiques sur le front-end.
    """
    nom = models.CharField(max_length=50, unique=True, verbose_name="Catégorie")
    description = models.TextField(blank=True, verbose_name="Description")
    couleur = models.CharField(max_length=20, default="#2e7d32", verbose_name="Couleur du badge")
    
    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
    
    def __str__(self):
        return self.nom

class Recette(models.Model):
    """
    Modèle central de l'application stockant les détails d'une recette.
    Gère les relations avec les types, catégories et les régimes santé spécifiques.
    """
    DIFFICULTE_CHOICES = [('facile', '😊 Facile'), ('moyen', '😐 Moyen'), ('difficile', '😰 Difficile')]
    COUT_CHOICES = [('bon_marche', '💰 Bon marché'), ('moyen', '💰💰 Moyen'), ('eleve', '💰💰💰 Élevé')]

    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recettes', verbose_name="Auteur")
    titre = models.CharField(max_length=200, verbose_name="Titre")
    description_courte = models.TextField(max_length=300, verbose_name="Description courte")
    ingredients = models.TextField(verbose_name="Ingrédients")
    etapes = models.TextField(verbose_name="Étapes")
    temps_preparation = models.IntegerField(verbose_name="Temps préparation (min)")
    temps_cuisson = models.IntegerField(default=0, verbose_name="Temps cuisson (min)")
    difficulte = models.CharField(max_length=20, choices=DIFFICULTE_CHOICES, default='moyen', verbose_name="Difficulté")
    cout = models.CharField(max_length=20, choices=COUT_CHOICES, default='moyen', verbose_name="Coût")
    nb_personnes = models.IntegerField(default=4, verbose_name="Nb personnes")
    image = models.ImageField(upload_to='recettes/', blank=True, null=True, verbose_name="Photo")
    video_url = models.URLField(blank=True, null=True, verbose_name="Lien Vidéo (YouTube/Vimeo)")
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date création")
    date_modification = models.DateTimeField(auto_now=True)
    est_publique = models.BooleanField(default=True, verbose_name="Publique")
    NIVEAU_CHOICES = [
        ('public', 'Tout public'),
        ('sante', 'Pack Santé+'),
        ('vip', 'Chef VIP'),
        ('master', 'Master Class'),
    ]
    NIVEAU_HIERARCHIE = {
        'public': 0,
        'sante': 1,
        'vip': 2,
        'master': 3,
    }
    niveau_requis = models.CharField(max_length=20, choices=NIVEAU_CHOICES, default='public', verbose_name="Niveau requis")
    
    types = models.ManyToManyField(TypeRecette, related_name='recettes', verbose_name="Types")
    categories = models.ManyToManyField(CategorieRecette, related_name='recettes', verbose_name="Catégories")
    regimes_compatibles = models.ManyToManyField('premium.Regime', related_name='recettes', blank=True, verbose_name="Régimes")

    class Meta:
        verbose_name = "Recette"
        verbose_name_plural = "Recettes"
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre

    @property
    def temps_total(self):
        """Calcule le temps total nécessaire (préparation + cuisson)"""
        return self.temps_preparation + self.temps_cuisson

    def check_access(self, user):
        """
        Vérifie si l'utilisateur a accès à cette recette selon son abonnement.
        """
        if self.niveau_requis == 'public':
            return True
        if not user.is_authenticated:
            return False
        if user.is_admin or user == self.auteur:
            return True
        if not user.is_premium:
            return False
            
        user_level = user.get_premium_level()
        if not user_level:
            return False
            
        return self.NIVEAU_HIERARCHIE.get(user_level, 0) >= self.NIVEAU_HIERARCHIE.get(self.niveau_requis, 0)
