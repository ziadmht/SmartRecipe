from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Photo de profil")
    bio = models.TextField(max_length=500, blank=True, verbose_name="À propos de moi")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    
    # Statuts
    is_premium = models.BooleanField(default=False, verbose_name="Compte premium")
    is_chef = models.BooleanField(default=False, verbose_name="Est un Chef professionnel")
    is_admin = models.BooleanField(default=False, verbose_name="Administrateur")
    is_verified = models.BooleanField(default=False, verbose_name="Chef Certifié (Badge Bleu)")
    
    # Système d'Abonnés (Following/Followers)
    following = models.ManyToManyField(
        'self', 
        through='Suivi', 
        through_fields=('suiveur', 'suivi'),
        symmetrical=False, 
        related_name='followers'
    )
    
    # Infos Pro
    titre_professionnel = models.CharField(max_length=100, blank=True, null=True, default="Passionné de cuisine")
    experience_annees = models.PositiveIntegerField(default=0)
    prix_consultation = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    
    premium_until = models.DateField(null=True, blank=True)
    regimes = models.ManyToManyField('premium.Regime', blank=True, related_name='utilisateurs')
    
    # Archivage des conversations
    conversations_archivees = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='archive_par')
    
    def save(self, *args, **kwargs):
        # Un administrateur ne peut pas être chef, et un chef doit être vérifié uniquement s'il est chef.
        if self.is_admin:
            self.is_chef = False
            self.is_verified = False
        if not self.is_chef:
            self.is_verified = False
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ['-date_joined']

    def __str__(self):
        return self.username

    def get_premium_level(self):
        """Retourne le type d'abonnement actif de l'utilisateur."""
        if not self.is_premium:
            return "Standard"
        from apps.premium.models import Abonnement
        last_sub = Abonnement.objects.filter(utilisateur=self, statut='actif').last()
        if last_sub:
            return last_sub.type_abonnement
        return "Sante"

class Suivi(models.Model):
    """Table de liaison pour le système d'abonnés."""
    suiveur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='suivis_effectues')
    suivi = models.ForeignKey(User, on_delete=models.CASCADE, related_name='suiveurs_recus')
    date_suivi = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('suiveur', 'suivi')

class Message(models.Model):
    TYPES = [
        ('texte', '💬 Texte'),
        ('audio', '🎙️ Audio'),
        ('recette', '📖 Recette')
    ]
    
    expediteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='envoyes')
    destinataire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recus')
    texte = models.TextField(blank=True, null=True, verbose_name="Contenu")
    vocal = models.FileField(upload_to='messages/vocaux/', blank=True, null=True, verbose_name="Audio")
    recette_partagee = models.ForeignKey('recipes.Recette', on_delete=models.SET_NULL, null=True, blank=True)
    emoji = models.CharField(max_length=10, blank=True, default="")
    date_envoi = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)
    type_message = models.CharField(max_length=20, choices=TYPES, default='texte')

    class Meta:
        ordering = ['date_envoi']
        verbose_name = "Message"
        verbose_name_plural = "Messages"

    def __str__(self):
        return f"{self.expediteur.username} → {self.destinataire.username}"

class ZoomMeeting(models.Model):
    STATUS_CHOICES = [
        ('planned', '📅 Programmé'),
        ('live', '🔴 EN DIRECT'),
        ('finished', '🏁 Terminé'),
    ]
    chef = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meetings')
    titre = models.CharField(max_length=200)
    date_heure = models.DateTimeField()
    date_limite_inscription = models.DateTimeField(null=True, blank=True)
    url_zoom = models.URLField()
    description = models.TextField(blank=True, null=True)
    participants = models.ManyToManyField(User, related_name='meetings_joined', blank=True)
    capacite_max = models.PositiveIntegerField(default=20)
    duree_minutes = models.PositiveIntegerField(default=60)
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')

    class Meta:
        ordering = ['date_heure']
        verbose_name = "Masterclass Zoom"
        verbose_name_plural = "Masterclass Zoom"

    @property
    def est_cloture(self):
        if self.statut == 'finished': return True
        if self.date_limite_inscription:
            return timezone.now() > self.date_limite_inscription
        return timezone.now() > self.date_heure
    
    @property
    def est_en_cours(self):
        """La session est officiellement en direct (activé par le chef)."""
        return self.statut == 'live'

    @property
    def est_termine(self):
        """La session est marquée comme terminée par le chef."""
        return self.statut == 'finished'
    
    @property
    def places_restantes(self):
        return self.capacite_max - self.participants.count()

class Notification(models.Model):
    TYPES = [
        ('session_alert', '⏰ Session imminente'),
        ('new_message', '💬 Nouveau message'),
        ('system', '⚙️ Système'),
    ]
    destinataire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    titre = models.CharField(max_length=200)
    message = models.TextField()
    type_notif = models.CharField(max_length=20, choices=TYPES, default='system')
    date_creation = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)
    lien = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.destinataire.username} - {self.titre}"

class AdminAction(models.Model):
    """
    Modèle pour tracer les actions administratives
    """
    ACTION_TYPES = [
        ('user_promote_chef', 'Promotion au rang de chef'),
        ('user_demote_chef', 'Rétrogradation de chef'),
        ('user_verify_chef', 'Certification de chef'),
        ('user_unverify_chef', 'Décertification de chef'),
        ('user_ban', 'Bannissement utilisateur'),
        ('user_unban', 'Débannissement utilisateur'),
        ('user_premium_grant', 'Attribution Premium'),
        ('user_premium_revoke', 'Révocation Premium'),
        ('recipe_publish', 'Publication recette'),
        ('recipe_unpublish', 'Dépublication recette'),
        ('recipe_delete', 'Suppression recette'),
        ('other', 'Autre action'),
    ]
    
    admin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='admin_actions')
    action_type = models.CharField(max_length=50, choices=ACTION_TYPES)
    target_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='admin_actions_received', null=True, blank=True)
    target_recipe = models.ForeignKey('recipes.Recette', on_delete=models.CASCADE, null=True, blank=True)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Action administrative"
        verbose_name_plural = "Actions administratives"
    
    def __str__(self):
        return f"{self.admin.username} - {self.get_action_type_display()} - {self.timestamp}"
