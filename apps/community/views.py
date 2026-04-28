from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q
from apps.recipes.models import Recette
from .models import Like, Favori, FavoriNews, Commentaire, Post, DirectPost, NewsArticle
from .forms import PostForm, DirectPostForm
from apps.accounts.models import User, Message
import urllib.request
import re
import xml.etree.ElementTree as ET
from django.utils import timezone
from datetime import timedelta
from email.utils import parsedate_to_datetime

@login_required
def post_create(request):
    """Permet aux utilisateurs de publier un post sur le FoodGram."""
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.auteur = request.user
            post.save()
            messages.success(request, "Votre moment a été partagé sur FoodGram !")
            return redirect('community:feed')
    else:
        form = PostForm()
    
    # On ne propose que ses propres recettes pour le lien
    form.fields['recette_liee'].queryset = Recette.objects.filter(auteur=request.user)
    
    return render(request, 'community/post_form.html', {'form': form})

@login_required
def feed(request):
    """Fil d'actualité social (Style Instagram) affichant les Posts."""
    posts = Post.objects.select_related('auteur', 'recette_liee').prefetch_related('commentaires', 'likes').order_by('-date_publication')
    user_likes = Like.objects.filter(utilisateur=request.user).values_list('post_id', flat=True)
    
    for p in posts:
        p.user_has_liked = p.id in user_likes
    
    # Récupérer les chefs suggérés (ceux qui ne sont pas déjà suivis)
    following_ids = request.user.following.values_list('id', flat=True)
    suggested_chefs = User.objects.filter(is_chef=True).exclude(id=request.user.id).exclude(id__in=following_ids)[:5]
    
    # Si pas assez de chefs, suggérer des utilisateurs actifs
    if suggested_chefs.count() < 3:
        extra_suggestions = User.objects.exclude(id=request.user.id).exclude(id__in=following_ids).exclude(id__in=suggested_chefs.values_list('id', flat=True))[:5]
        suggested_chefs = list(suggested_chefs) + list(extra_suggestions)
    
    # Récupérer les dernières recettes
    latest_recipes = Recette.objects.all().order_by('-date_creation')[:5]
        
    return render(request, 'community/feed.html', {
        'posts': posts,
        'suggested_chefs': suggested_chefs,
        'latest_recipes': latest_recipes
    })

@login_required
def add_comment(request, post_id):
    """Ajoute un commentaire à un Post social."""
    if request.method == 'POST':
        try:
            post = Post.objects.get(id=post_id)
        except Post.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': "Post inexistant"})
            messages.error(request, "Ce post n'existe plus ou a été supprimé.")
            return redirect('community:feed')
        
        contenu = request.POST.get('contenu', '').strip()
        if contenu:
            comment = Commentaire.objects.create(
                utilisateur=request.user,
                post=post,
                contenu=contenu
            )
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'username': request.user.username,
                    'contenu': comment.contenu,
                    'avatar_url': request.user.avatar.url if request.user.avatar else f"https://ui-avatars.com/api/?name={request.user.username}",
                    'date': "à l'instant"
                })
            
            messages.success(request, "💬 Commentaire ajouté !")
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': "Vide"})
            messages.error(request, "Le commentaire ne peut pas être vide.")
    
    return redirect(request.META.get('HTTP_REFERER', 'community:feed'))

@login_required
def toggle_like_post(request, post_id):
    """Action AJAX pour aimer un Post social."""
    post = get_object_or_404(Post, id=post_id)
    like, created = Like.objects.get_or_create(utilisateur=request.user, post=post)
    if not created: 
        like.delete()
        liked = False
    else: 
        liked = True
    return JsonResponse({'liked': liked, 'count': post.likes.count()})

@login_required
def news_feed(request):
    """Agrégateur de News Intelligent."""
    expired_date = timezone.now() - timedelta(days=7)
    NewsArticle.objects.filter(date_published__lt=expired_date).exclude(favoris__isnull=False).delete()

    sources = [
        ("https://www.lemonde.fr/m-gastronomie/rss_full.xml", "Le Monde Gastronomie"),
        ("https://news.google.com/rss/search?q=cuisine+gastronomie+recette&hl=fr&gl=FR&ceid=FR:fr", "Actualité Culinaire")
    ]

    for url, default_source in sources:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                content = response.read()
                root = ET.fromstring(content)
                ns = {'media': 'http://search.yahoo.com/mrss/'}
                for item in root.findall(".//item")[:10]:
                    link = item.find("link").text
                    if not NewsArticle.objects.filter(link=link).exists():
                        title = item.find("title").text
                        pub_date_str = item.find("pubDate").text
                        pub_date = parsedate_to_datetime(pub_date_str)
                        image_url = None
                        media = item.find("media:content", ns)
                        if media is not None: 
                            image_url = media.get("url")
                        if not image_url:
                            encl = item.find("enclosure")
                            if encl is not None: 
                                image_url = encl.get("url")
                        if not image_url:
                            desc = item.find("description")
                            if desc is not None and desc.text:
                                img_match = re.search(r'<img[^>]+src="([^">]+)"', desc.text)
                                if img_match: 
                                    image_url = img_match.group(1)
                        if not image_url:
                            image_url = f"https://picsum.photos/800/600?random&food"

                        NewsArticle.objects.create(
                            title=title.split(" - ")[0],
                            link=link,
                            image_url=image_url,
                            source=default_source,
                            date_published=pub_date
                        )
        except Exception: 
            pass

    articles = NewsArticle.objects.all().order_by('-date_published')
    user_favs = FavoriNews.objects.filter(utilisateur=request.user).values_list('article_id', flat=True)
    for art in articles: 
        art.user_has_favori = art.id in user_favs
    return render(request, 'community/news.html', {'news': articles})

@login_required
def toggle_favorite_news(request, article_id):
    try:
        article = NewsArticle.objects.get(id=article_id)
    except NewsArticle.DoesNotExist:
        return redirect('community:news_feed')
    fav, created = FavoriNews.objects.get_or_create(utilisateur=request.user, article=article)
    if not created: 
        fav.delete()
    return redirect(request.META.get('HTTP_REFERER', 'community:news_feed'))

@login_required
def favorites(request):
    favoris = Recette.objects.filter(favoris__utilisateur=request.user).order_by('-date_creation')
    news_favoris = NewsArticle.objects.filter(favoris__utilisateur=request.user).order_by('-date_published')
    return render(request, 'community/favorites.html', {'favoris': favoris, 'news_favoris': news_favoris})

@login_required
def toggle_like(request, recipe_id):
    recipe = get_object_or_404(Recette, id=recipe_id)
    like, created = Like.objects.get_or_create(utilisateur=request.user, recette=recipe)
    if not created: 
        like.delete()
        liked = False
    else: 
        liked = True
    return JsonResponse({'liked': liked, 'count': recipe.likes.count()})

@login_required
def toggle_favorite(request, recipe_id):
    recipe = get_object_or_404(Recette, id=recipe_id)
    favorite, created = Favori.objects.get_or_create(utilisateur=request.user, recette=recipe)
    if not created: 
        favorite.delete()
        faved = False
    else: 
        faved = True
    return JsonResponse({'favorited': faved})

@login_required
def direct_post_create(request, recipient_id):
    """Créer et envoyer un post direct à un utilisateur"""
    recipient = get_object_or_404(User, id=recipient_id)
    
    # Vérification basique: pas de message à soi-même
    if recipient == request.user:
        messages.error(request, "Vous ne pouvez pas vous envoyer des messages.")
        return redirect('accounts:messages')
    
    if request.method == 'POST':
        form = DirectPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.expediteur = request.user
            post.destinataire = recipient
            post.save()
            messages.success(request, f"Post envoyé à {recipient.username}!")
            return redirect('accounts:messages')
    else:
        form = DirectPostForm()
        form.fields['recette_liee'].queryset = Recette.objects.filter(auteur=request.user)
    
    return render(request, 'community/direct_post_form.html', {
        'form': form,
        'recipient': recipient
    })

@login_required
def direct_posts_list(request, user_id):
    """Afficher les posts directs reçus d'un utilisateur"""
    other_user = get_object_or_404(User, id=user_id)
    
    # Récupérer les posts (envoyés et reçus)
    direct_posts = DirectPost.objects.filter(
        (Q(expediteur=request.user) & Q(destinataire=other_user)) |
        (Q(expediteur=other_user) & Q(destinataire=request.user))
    ).order_by('-date_envoi')
    
    # Marquer comme vu
    DirectPost.objects.filter(expediteur=other_user, destinataire=request.user).update(vu=True)
    
    return render(request, 'community/direct_posts.html', {
        'posts': direct_posts,
        'other_user': other_user
    })

@login_required
def get_follows(request):
    """
    Retourner la liste des utilisateurs que request.user suit (pour le partage de posts).
    """
    follows = request.user.following.all().order_by('username')
    
    follows_list = []
    for f in follows:
        avatar_url = None
        if f.avatar:
            avatar_url = f.avatar.url
        
        follows_list.append({
            'id': f.id,
            'username': f.username,
            'avatar': avatar_url,
            'full_name': f"{f.first_name} {f.last_name}".strip()
        })
    
    return JsonResponse({'follows': follows_list})

@login_required
def share_post_to_user(request, post_id, recipient_id):
    """
    Envoyer un post du FoodGram à un utilisateur via messagerie directe (AJAX).
    """
    post = get_object_or_404(Post, id=post_id)
    recipient = get_object_or_404(User, id=recipient_id)
    
    # Créer un DirectPost
    DirectPost.objects.create(
        expediteur=request.user,
        destinataire=recipient,
        image=post.image,
        legende=post.legende,
        recette_liee=post.recette_liee
    )
    
    return JsonResponse({'success': True, 'message': f'Post partagé avec {recipient.username}!'})

@login_required
def repost_post(request, post_id):
    """
    Republier un post (moment) d'un autre utilisateur sur son propre fil (Style LinkedIn).
    """
    original_post = get_object_or_404(Post, id=post_id)
    
    # Créer le repost
    new_post = Post.objects.create(
        auteur=request.user,
        legende=f"Partage du moment de @{original_post.auteur.username}",
        repost_de=original_post,
        recette_liee=original_post.recette_liee
    )
    
    messages.success(request, "✨ Moment partagé sur votre fil !")
    return redirect('community:feed')

def admin_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin:
            messages.error(request, "Accès refusé. Vous devez être administrateur.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper

@admin_required
def admin_news_list(request):
    """Vue d'administration pour gérer les articles de presse."""
    articles = NewsArticle.objects.all().order_by('-date_published')
    return render(request, 'community/admin_news.html', {'articles': articles})

@admin_required
def admin_delete_article(request, article_id):
    """Supprime un article de presse via l'interface d'administration."""
    article = get_object_or_404(NewsArticle, id=article_id)
    title = article.title
    article.delete()
    messages.success(request, f"L'article '{title}' a été supprimé.")
    return redirect('community:admin_news_list')
