from django.db import models
from django.conf import settings

class Like(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='likes')
    recette = models.ForeignKey('recipes.Recette', on_delete=models.CASCADE, related_name='likes', null=True, blank=True)
    post = models.ForeignKey('Post', on_delete=models.CASCADE, related_name='likes', null=True, blank=True)
    date_like = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Like"
        verbose_name_plural = "Likes"
        constraints = [
            models.UniqueConstraint(
                fields=['utilisateur', 'recette'],
                condition=models.Q(recette__isnull=False),
                name='unique_like_recette'
            ),
            models.UniqueConstraint(
                fields=['utilisateur', 'post'],
                condition=models.Q(post__isnull=False),
                name='unique_like_post'
            )
        ]
    
    def __str__(self):
        target = self.recette or self.post or "Unknown"
        return f"{self.utilisateur.username} ❤️ {target}"

class Post(models.Model):
    """
    Modèle pour le réseau social (Instagram-style).
    Ce ne sont pas des recettes, mais des partages d'expériences ou de moments culinaires.
    """
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts')
    image = models.ImageField(upload_to='posts/', verbose_name="Photo du moment", null=True, blank=True)
    legende = models.TextField(max_length=500, verbose_name="Légende")
    recette_liee = models.ForeignKey('recipes.Recette', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Lien vers une recette")
    
    # Système de republication (Style LinkedIn)
    repost_de = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='reposts')
    
    date_publication = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_publication']

    def __str__(self):
        return f"Post de {self.auteur.username} ({self.date_publication})"

class DirectPost(models.Model):
    """
    Post direct d'un utilisateur à un autre (comme Instagram DM avec image).
    Permet aux utilisateurs d'envoyer des posts/photos directs à leurs contacts.
    """
    expediteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='direct_posts_envoyes')
    destinataire = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='direct_posts_recus')
    image = models.ImageField(upload_to='direct_posts/', blank=True, null=True)
    legende = models.TextField(max_length=500, blank=True)
    recette_liee = models.ForeignKey('recipes.Recette', on_delete=models.SET_NULL, null=True, blank=True)
    date_envoi = models.DateTimeField(auto_now_add=True)
    vu = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date_envoi']
        verbose_name = "Post Direct"
        verbose_name_plural = "Posts Directs"

    def __str__(self):
        return f"{self.expediteur.username} → {self.destinataire.username}"

class Commentaire(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='commentaires')
    recette = models.ForeignKey('recipes.Recette', on_delete=models.CASCADE, related_name='commentaires', null=True, blank=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='commentaires', null=True, blank=True)
    contenu = models.TextField()
    date_post = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_post']

class NewsArticle(models.Model):
    title = models.CharField(max_length=300)
    link = models.URLField(unique=True)
    image = models.ImageField(upload_to='news/', blank=True, null=True, verbose_name="Image illustrative local")
    image_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="URL Image externe")
    description = models.TextField(blank=True, verbose_name="Résumé/Description")
    source = models.CharField(max_length=100)
    date_published = models.DateTimeField()
    date_fetched = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_published']
    
    def get_image(self):
        if self.image:
            return self.image.url
        return self.image_url or "https://via.placeholder.com/600x400?text=Cuisine"

class Favori(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favoris')
    recette = models.ForeignKey('recipes.Recette', on_delete=models.CASCADE, related_name='favoris')
    date_ajout = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ['utilisateur', 'recette']

class FavoriNews(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favoris_news')
    article = models.ForeignKey(NewsArticle, on_delete=models.CASCADE, related_name='favoris')
    date_ajout = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ['utilisateur', 'article']
