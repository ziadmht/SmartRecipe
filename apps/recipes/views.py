import re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from .models import Recette, TypeRecette, CategorieRecette
from .forms import RecetteForm
from .validators import validate_ingredients_vs_regimes, get_compatible_regimes

def convert_video_url_to_embed(video_url):
    """Convertit une URL vidéo (YouTube, Vimeo) en URL embed robuste"""
    if not video_url:
        return None
    
    # YouTube formats
    if 'youtube.com' in video_url or 'youtu.be' in video_url:
        video_id = None
        if 'v=' in video_url:
            video_id = re.search(r'v=([^&]+)', video_url).group(1)
        elif 'youtu.be/' in video_url:
            video_id = video_url.split('youtu.be/')[1].split('?')[0]
        elif 'youtube.com/embed/' in video_url:
            video_id = video_url.split('youtube.com/embed/')[1].split('?')[0]
        elif 'youtube.com/shorts/' in video_url:
            video_id = video_url.split('youtube.com/shorts/')[1].split('?')[0]
        
        if video_id:
            return f"https://www.youtube.com/embed/{video_id}"
    
    # Vimeo format: https://vimeo.com/ID
    elif 'vimeo.com' in video_url:
        if 'player.vimeo.com/video/' in video_url:
            return video_url
        match = re.search(r'vimeo\.com/(\d+)', video_url)
        if match:
            return f"https://player.vimeo.com/video/{match.group(1)}"
    
    return video_url

def home(request):
    """Page d'accueil intelligente avec recommandations alimentaires."""
    all_recettes = Recette.objects.filter(est_publique=True).order_by('-date_creation')

    if request.user.is_authenticated:
        # Recommandations basées sur les régimes
        user_regimes = request.user.regimes.all()
        recettes_recommandees = []
        
        if user_regimes.exists():
            # Recettes compatibles avec les régimes choisis
            recettes_recommandees = Recette.objects.filter(
                est_publique=True,
                regimes_compatibles__in=user_regimes
            ).distinct().order_by('?')[:3]
        
        context = {
            'recettes_recommandees': recettes_recommandees,
            'recettes_generales': all_recettes[:6],
            'user_regimes': user_regimes,
            'has_regime': user_regimes.exists()
        }
    else:
        # Pour les invités
        context = {
            'recettes_generales': all_recettes[:6],
        }
        
    return render(request, 'home.html', context)

def about(request):
    return render(request, 'about.html', {'title': 'À propos'})

@login_required
def recipe_list(request):
    """Liste de toutes les recettes avec filtres avancés incluant régimes"""
    recettes = Recette.objects.filter(est_publique=True).order_by('-date_creation')
    
    # Récupérer les filtres
    type_id = request.GET.get('type')
    categorie_id = request.GET.get('categorie')
    difficulte = request.GET.get('difficulte')
    search_query = request.GET.get('q')
    apply_regime_filter = request.GET.get('regime_filter', 'on') == 'on'
    
    if type_id: recettes = recettes.filter(types__id=type_id)
    if categorie_id: recettes = recettes.filter(categories__id=categorie_id)
    if difficulte: recettes = recettes.filter(difficulte=difficulte)
    if search_query:
        recettes = recettes.filter(
            Q(titre__icontains=search_query) |
            Q(description_courte__icontains=search_query) |
            Q(ingredients__icontains=search_query)
        ).distinct()
    
    # FILTRER PAR RÉGIME DE L'UTILISATEUR (optionnel)
    user_regimes = request.user.regimes.all()
    if user_regimes.exists() and apply_regime_filter:
        recettes = recettes.filter(
            Q(regimes_compatibles__in=user_regimes) | Q(regimes_compatibles__isnull=True)
        ).distinct()
    
    total_found = recettes.count()
    paginator = Paginator(recettes, 6)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'page_obj': page_obj,
        'types': TypeRecette.objects.all(),
        'categories': CategorieRecette.objects.all(),
        'total_recettes': total_found,
        'search_query': search_query,
        'current_type': type_id,
        'current_categorie': categorie_id,
        'current_difficulte': difficulte,
    }
    return render(request, 'recipes/recipe_list.html', context)

@login_required
def recipe_detail(request, pk):
    """Détail d'une recette (Réservé aux membres avec accès vérifié)"""
    recette = get_object_or_404(Recette, pk=pk)
    
    # 1. Vérification Visibilité Publique/Privée
    if not recette.est_publique and recette.auteur != request.user:
        messages.error(request, "Cette recette est privée.")
        return redirect('recipes:list')
    
    # 2. Vérification Niveau Premium
    if not recette.check_access(request.user):
        messages.warning(request, f"🔒 Cette recette est réservée aux membres ayant le niveau '{recette.get_niveau_requis_display()}'.")
        return redirect('premium:home')
    
    ingredients_list = [i.strip() for i in recette.ingredients.split('\n') if i.strip()]
    etapes_list = [e.strip() for e in recette.etapes.split('\n') if e.strip()]
    
    # Vérification réelle des likes et favoris
    from apps.community.models import Like, Favori
    user_has_liked = Like.objects.filter(utilisateur=request.user, recette=recette).exists()
    user_has_favori = Favori.objects.filter(utilisateur=request.user, recette=recette).exists()
    likes_count = recette.likes.count()
    
    # Convertir l'URL vidéo en format embed
    video_embed_url = convert_video_url_to_embed(recette.video_url)
    
    context = {
        'recette': recette,
        'video_embed_url': video_embed_url,
        'ingredients_list': ingredients_list,
        'etapes_list': etapes_list,
        'likes_count': likes_count, 
        'user_has_liked': user_has_liked,
        'user_has_favori': user_has_favori,
    }
    return render(request, 'recipes/recipe_detail.html', context)

@login_required
def my_recipes(request):
    mes_recettes = Recette.objects.filter(auteur=request.user).order_by('-date_creation')
    context = {
        'recettes': mes_recettes,
        'total_recettes': mes_recettes.count(),
        'recettes_publiques': mes_recettes.filter(est_publique=True).count(),
        'recettes_privees': mes_recettes.filter(est_publique=False).count(),
    }
    return render(request, 'recipes/my_recipes.html', context)

@login_required
def recipe_create(request):
    """Créer une recette avec validation des ingrédients vs régimes"""
    if request.method == 'POST':
        form = RecetteForm(request.POST, request.FILES)
        if form.is_valid():
            # Valider les ingrédients vs régimes sélectionnés
            ingredients = form.cleaned_data.get('ingredients', '')
            selected_regimes = form.cleaned_data.get('regimes_compatibles', [])
            
            if selected_regimes:
                is_valid, conflicts = validate_ingredients_vs_regimes(ingredients, selected_regimes)
                
                if not is_valid:
                    # Afficher les conflits
                    error_msg = "⚠️ Conflit détecté! Les ingrédients suivants ne sont pas compatibles avec vos régimes sélectionnés:\n"
                    for regime, conflicting_items in conflicts.items():
                        error_msg += f"\n• {regime}: {', '.join(conflicting_items)}"
                    messages.error(request, error_msg)
                    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': 'Nouvelle Recette'})
            
            # Sauvegarder si pas de conflits
            recette = form.save(commit=False)
            recette.auteur = request.user
            recette.save()
            form.save_m2m()
            
            # NOTIFICATION AUX ABONNÉS
            from apps.accounts.models import Notification
            followers = request.user.followers.all()
            for follower in followers:
                Notification.objects.create(
                    destinataire=follower,
                    titre=f"👩‍🍳 Nouvelle recette de {request.user.username}",
                    message=f"Le chef vient de publier : {recette.titre}. Allez vite voir !",
                    type_notif='system',
                    lien=f"/recettes/{recette.id}/"
                )

            messages.success(request, f"✅ '{recette.titre}' a été ajoutée!")
            return redirect('recipes:detail', pk=recette.pk)
    else:
        form = RecetteForm()
    
    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': 'Nouvelle Recette'})

@login_required
def recipe_update(request, pk):
    """Modifier une recette (Seulement l'auteur) avec validation des ingrédients vs régimes"""
    recette = get_object_or_404(Recette, pk=pk)
    
    # Vérification de sécurité : Seul l'auteur peut modifier
    if recette.auteur != request.user:
        messages.error(request, "Action non autorisée: Vous n'êtes pas l'auteur.")
        return redirect('recipes:detail', pk=recette.pk)
        
    if request.method == 'POST':
        form = RecetteForm(request.POST, request.FILES, instance=recette)
        if form.is_valid():
            # Valider les ingrédients vs régimes
            ingredients = form.cleaned_data.get('ingredients', '')
            selected_regimes = form.cleaned_data.get('regimes_compatibles', [])
            
            if selected_regimes:
                is_valid, conflicts = validate_ingredients_vs_regimes(ingredients, selected_regimes)
                
                if not is_valid:
                    error_msg = "Conflit détecté! Les ingrédients suivants ne sont pas compatibles avec vos régimes:\n"
                    for regime, conflicting_items in conflicts.items():
                        error_msg += f"\n• {regime}: {', '.join(conflicting_items)}"
                    messages.error(request, error_msg)
                    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': 'Modifier la Recette'})
            
            form.save()
            messages.success(request, "✅ Recette mise à jour avec succès !")
            return redirect('recipes:detail', pk=recette.pk)
    else:
        form = RecetteForm(instance=recette)
    
    return render(request, 'recipes/recipe_form.html', {'form': form, 'title': 'Modifier la Recette'})

@login_required
def recipe_delete(request, pk):
    """Supprimer une recette (Seulement l'auteur)"""
    recette = get_object_or_404(Recette, pk=pk)
    
    # Vérification de sécurité : Seul l'auteur peut supprimer
    if recette.auteur != request.user:
        messages.error(request, "🛡️ Action non autorisée : Vous ne pouvez pas supprimer cette recette.")
        return redirect('recipes:detail', pk=recette.pk)
        
    if request.method == 'POST':
        titre = recette.titre
        recette.delete()
        messages.success(request, f"🗑️ La recette '{titre}' a été supprimée.")
        return redirect('recipes:my_recipes')
    return render(request, 'recipes/recipe_confirm_delete.html', {'recette': recette})

@login_required
def republish_recipe(request, recipe_id):
    """Republier une recette existante comme post social (Style LinkedIn)"""
    from apps.community.models import Post
    
    recette = get_object_or_404(Recette, id=recipe_id)
    
    # Créer un post simple qui pointe vers la recette
    post = Post.objects.create(
        auteur=request.user,
        legende=f"📢 Je partage ma recette : {recette.titre} ! Découvrez comment la préparer étape par étape.",
        recette_liee=recette,
        image=recette.image if recette.image else None
    )
    
    messages.success(request, f"✨ La recette '{recette.titre}' a été partagée sur le FoodGram !")
    return redirect('community:feed')
