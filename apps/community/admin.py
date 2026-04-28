from django.contrib import admin
from .models import Like, Post, DirectPost, Commentaire, NewsArticle, Favori, FavoriNews

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('auteur', 'legende', 'date_publication', 'recette_liee')
    list_filter = ('date_publication',)
    search_fields = ('auteur__username', 'legende')

@admin.register(DirectPost)
class DirectPostAdmin(admin.ModelAdmin):
    list_display = ('expediteur', 'destinataire', 'legende', 'date_envoi', 'vu')
    list_filter = ('vu', 'date_envoi')
    search_fields = ('expediteur__username', 'destinataire__username', 'legende')

@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'contenu', 'date_post')
    list_filter = ('date_post',)
    search_fields = ('utilisateur__username', 'contenu')

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'recette', 'post', 'date_like')
    list_filter = ('date_like',)

@admin.register(Favori)
class FavoriAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'recette', 'date_ajout')
    list_filter = ('date_ajout',)

@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'source', 'date_published')
    list_filter = ('date_published', 'source')
    search_fields = ('title', 'description')

@admin.register(FavoriNews)
class FavoriNewsAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'article', 'date_ajout')
    list_filter = ('date_ajout',)