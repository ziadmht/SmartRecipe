from django.db import models
from django.conf import settings

class Regime(models.Model):
    """
    Régime alimentaire pour personnes avec restrictions
    """
    nom = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nom du régime"
    )
    description = models.TextField(
        verbose_name="Description"
    )
    ingredients_a_eviter = models.TextField(
        verbose_name="Ingrédients à éviter"
    )
    icone = models.CharField(
        max_length=50,
        default="🩺",
        verbose_name="Émoji"
    )
    
    class Meta:
        verbose_name = "Régime"
        verbose_name_plural = "Régimes"
        ordering = ['nom']
    
    def __str__(self):
        return f"{self.icone} {self.nom}"

class Abonnement(models.Model):
    """
    Modèle pour simuler les abonnements premium avec niveaux
    """
    PLAN_CHOICES = [
        ('sante', 'Pack Santé+'),
        ('vip', 'Chef VIP'),
        ('master', 'Master Class'),
    ]
    STATUT_CHOICES = [
        ('actif', '✅ Actif'),
        ('expire', '⏰ Expiré'),
        ('annule', '❌ Annulé'),
    ]
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='abonnements',
        verbose_name="Utilisateur"
    )
    type_abonnement = models.CharField(max_length=20, choices=PLAN_CHOICES, default='sante')
    date_debut = models.DateField(auto_now_add=True)
    date_fin = models.DateField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='actif')
    
    class Meta:
        verbose_name = "Abonnement"
        verbose_name_plural = "Abonnements"
