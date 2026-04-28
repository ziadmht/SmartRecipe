from django.shortcuts import render, redirect, get_object_or_404
from datetime import timedelta
from django.http import JsonResponse, HttpResponseRedirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import User, Message, ZoomMeeting, Suivi, AdminAction
from apps.recipes.models import Recette
from apps.premium.models import Abonnement
from apps.community.models import Post, Commentaire, DirectPost

def admin_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin:
            messages.error(request, "Accès refusé. Vous devez être administrateur.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper

@login_required
def share_recipe_message(request, recipe_id):
    """
    Partage une recette à un ami via messagerie.
    """
    if request.method == 'POST':
        recipe = get_object_or_404(Recette, id=recipe_id)
        recipient_username = request.POST.get('recipient_username')
        recipient = get_object_or_404(User, username=recipient_username)
        
        Message.objects.create(
            expediteur=request.user,
            destinataire=recipient,
            texte=f"Salut ! Je partage avec toi cette recette : {recipe.titre}",
            recette_partagee=recipe
        )
        return JsonResponse({'status': 'success', 'message': 'Recette partagée !'})
    return JsonResponse({'status': 'error'}, status=400)

@login_required
def toggle_follow(request, user_id):
    """
    Système de Follow/Unfollow pour créer des connexions (amis).
    """
    user_to_follow = get_object_or_404(User, id=user_id)
    if user_to_follow == request.user:
        return JsonResponse({'error': 'Impossible de se suivre soi-même'}, status=400)
    
    suivi, created = Suivi.objects.get_or_create(suiveur=request.user, suivi=user_to_follow)
    
    if not created:
        suivi.delete()
        is_following = False
    else:
        is_following = True
        
    return JsonResponse({
        'is_following': is_following,
        'followers_count': user_to_follow.followers.count()
    })

@login_required
def login_success_redirect(request):
    """Redirige l'utilisateur vers le bon dashboard selon son rôle après connexion."""
    if request.user.is_admin:
        return redirect('accounts:admin_dashboard')
    elif request.user.is_chef:
        return redirect('accounts:chef_dashboard')
    else:
        return redirect('home')

@login_required
def messages_view(request):
    """
    Interface de messagerie intelligente triée par activité avec badges de notifications.
    """
    from apps.community.models import DirectPost
    from django.db.models import Max, Count, Q

    # 1. Identifier tous les contacts potentiels
    my_following = list(request.user.following.all())
    my_followers = list(request.user.followers.all())
    contacts_set = set(my_following + my_followers)

    if request.user.is_premium:
        chefs = list(User.objects.filter(is_chef=True).exclude(id=request.user.id))
        contacts_set.update(chefs)

    # Récupérer les IDs de tous ceux avec qui il y a un historique
    sent_to = Message.objects.filter(expediteur=request.user).values_list('destinataire_id', flat=True)
    received_from = Message.objects.filter(destinataire=request.user).values_list('expediteur_id', flat=True)
    sent_posts = DirectPost.objects.filter(expediteur=request.user).values_list('destinataire_id', flat=True)
    received_posts = DirectPost.objects.filter(destinataire=request.user).values_list('expediteur_id', flat=True)

    flat_ids = set(list(sent_to) + list(received_from) + list(sent_posts) + list(received_posts))
    existing_users = User.objects.filter(id__in=flat_ids).exclude(id=request.user.id)
    contacts_set.update(existing_users)

    # 2. Enrichir et Trier les contacts par dernière activité
    enriched_contacts = []
    for u in contacts_set:
        last_msg = Message.objects.filter(
            (Q(expediteur=request.user) & Q(destinataire=u)) |
            (Q(expediteur=u) & Q(destinataire=request.user))
        ).order_by('-date_envoi').first()
        
        last_post = DirectPost.objects.filter(
            (Q(expediteur=request.user) & Q(destinataire=u)) |
            (Q(expediteur=u) & Q(destinataire=request.user))
        ).order_by('-date_envoi').first()

        # Date de dernière activité
        dates = []
        if last_msg: dates.append(last_msg.date_envoi)
        if last_post: dates.append(last_post.date_envoi)
        u.last_activity = max(dates) if dates else u.date_joined

        # Nombre de messages non lus de ce contact
        u.unread_count = Message.objects.filter(expediteur=u, destinataire=request.user, lu=False).count()
        u.unread_count += DirectPost.objects.filter(expediteur=u, destinataire=request.user, vu=False).count()
        
        # Aperçu du dernier texte
        u.last_text = last_msg.texte if last_msg else ("Photo partagée" if last_post else "Démarrer la discussion")
        
        enriched_contacts.append(u)

    # Tri : Activité la plus récente en premier
    enriched_contacts.sort(key=lambda x: x.last_activity, reverse=True)

    # Gestion de l'archivage
    show_archived = request.GET.get('show_archived') == '1'
    archived_ids = request.user.conversations_archivees.values_list('id', flat=True)
    
    if show_archived:
        final_contacts = [u for u in enriched_contacts if u.id in archived_ids]
    else:
        final_contacts = [u for u in enriched_contacts if u.id not in archived_ids]

    active_contact = None
    conversation = []
    username_with = request.GET.get('with')

    if username_with:
        active_contact = get_object_or_404(User, username=username_with)
        
        # Marquer comme lus
        Message.objects.filter(expediteur=active_contact, destinataire=request.user, lu=False).update(lu=True)
        DirectPost.objects.filter(expediteur=active_contact, destinataire=request.user, vu=False).update(vu=True)

        msgs_list = list(Message.objects.filter(
            (Q(expediteur=request.user) & Q(destinataire=active_contact)) |
            (Q(expediteur=active_contact) & Q(destinataire=request.user))
        ).order_by('date_envoi'))

        posts_list = list(DirectPost.objects.filter(
            (Q(expediteur=request.user) & Q(destinataire=active_contact)) |
            (Q(expediteur=active_contact) & Q(destinataire=request.user))
        ).order_by('date_envoi'))

        conversation = sorted(msgs_list + posts_list, key=lambda x: x.date_envoi if hasattr(x, 'date_envoi') else x.date_publication)

    return render(request, 'accounts/messages.html', {
        'contacts': final_contacts,
        'active_contact': active_contact,
        'conversation': conversation,
        'show_archived': show_archived,
        'archived_count': len(archived_ids)
    })

@login_required
def send_direct_message(request, recipient_id):
    """
    Traite l'envoi d'un message direct (Texte, Audio, Emoji ou Partage).
    """
    if request.method == 'POST':
        recipient = get_object_or_404(User, id=recipient_id)
        
        texte = request.POST.get('texte', '').strip()
        emoji = request.POST.get('emoji', '').strip()
        vocal = request.FILES.get('vocal')
        recette_id = request.POST.get('recette_id')
        
        # Au moins un contenu requis
        if not texte and not vocal and not recette_id and not emoji:
            messages.error(request, "Le message ne peut pas être vide.")
            return redirect(f'/compte/messages/?with={recipient.username}')
        
        # Déterminer le type de message
        msg_type = 'texte'
        if vocal:
            msg_type = 'audio'
        elif recette_id:
            msg_type = 'recette'
        
        msg = Message.objects.create(
            expediteur=request.user,
            destinataire=recipient,
            texte=texte,
            emoji=emoji,
            vocal=vocal,
            type_message=msg_type
        )
        
        if recette_id:
            recette = get_object_or_404(Recette, id=recette_id)
            msg.recette_partagee = recette
            msg.save()
            
        return redirect(f'/compte/messages/?with={recipient.username}')
    
    return redirect('accounts:messages')

@login_required
def toggle_meeting_status(request, meeting_id, action):
    """Permet au chef de démarrer ou arrêter manuellement sa session."""
    meeting = get_object_or_404(ZoomMeeting, id=meeting_id, chef=request.user)
    
    if action == 'start':
        meeting.statut = 'live'
        messages.success(request, f"La session '{meeting.titre}' est maintenant EN DIRECT 🔴")
    elif action == 'stop':
        meeting.statut = 'finished'
        messages.warning(request, f"La session '{meeting.titre}' est terminée 🏁")
    
    meeting.save()
    return redirect('accounts:chef_dashboard')

@login_required
def register_for_meeting(request, meeting_id):
    """Permet à un utilisateur Master Class de s'inscrire."""
    meeting = get_object_or_404(ZoomMeeting, id=meeting_id)
    
    # VERIFICATION DU PACK MASTER
    premium_level = request.user.get_premium_level()
    if premium_level != 'master':
        messages.error(request, "L'inscription aux Masterclass est réservée exclusivement au pack 'MASTER CLASS' 🎓")
        return redirect('premium:home')
        
    if meeting.statut != 'planned':
        messages.error(request, "Les inscriptions pour cette session sont closes.")
        return redirect('premium:home')

    if meeting.participants.count() >= meeting.capacite_max:
        messages.error(request, "Désolé, cette session est complète.")
        return redirect('premium:home')
        
    meeting.participants.add(request.user)
    messages.success(request, f"Inscription confirmée pour la Masterclass : {meeting.titre}")
    return redirect('premium:home')

@login_required
def chef_dashboard(request):
    """
    Espace privé pour les chefs : Algorithme de rémunération SmartChef.
    """
    if not request.user.is_chef or request.user.is_admin:
        messages.error(request, "Accès réservé aux chefs professionnels.")
        return redirect('home')
    
    from django.db.models import Count, Q
    from apps.community.models import Like, Favori, Post, DirectPost
    
    mes_recettes = Recette.objects.filter(auteur=request.user).annotate(
        nb_likes=Count('likes', distinct=True),
        nb_favoris=Count('favoris', distinct=True)
    )
    
    # 1. Calcul Engagement (Likes/Shares)
    total_likes = sum(r.nb_likes for r in mes_recettes)
    nb_partages_msg = Message.objects.filter(recette_partagee__auteur=request.user).count()
    nb_partages_post = Post.objects.filter(recette_liee__auteur=request.user).count()
    nb_partages_direct = DirectPost.objects.filter(recette_liee__auteur=request.user).count()
    total_shares = nb_partages_msg + nb_partages_post + nb_partages_direct
    
    revenus_engagement = (total_likes * 0.10) + (total_shares * 0.50)
    
    # 2. Calcul Masterclasses (Participants)
    from django.db.models import F, ExpressionWrapper, FloatField
    mon_planning = ZoomMeeting.objects.filter(chef=request.user).annotate(
        nb_participants=Count('participants', distinct=True)
    ).annotate(
        gains_session=ExpressionWrapper(F('nb_participants') * 5.0, output_field=FloatField())
    ).order_by('date_heure')
    
    total_participants = sum(m.nb_participants for m in mon_planning)
    revenus_masterclass = total_participants * 5.0  # 5€ par participant inscrit
    
    # 3. Part Premium (Rôle de convertisseur)
    mes_recettes_ids = mes_recettes.values_list('id', flat=True)
    
    # IDs des users Premium ayant mis en favori
    premium_favs = Favori.objects.filter(
        recette_id__in=mes_recettes_ids,
        utilisateur__is_premium=True
    ).values_list('utilisateur_id', flat=True)
    
    # IDs des users Premium suivant le chef
    premium_followers = request.user.followers.filter(
        is_premium=True
    ).values_list('id', flat=True)
    
    # Fusion des deux listes (sans doublons)
    influenced_ids = set(list(premium_favs) + list(premium_followers))
    users_premium_influenced = len(influenced_ids)
    
    revenus_premium_role = users_premium_influenced * 2.50 # 2.50€ par membre premium "influencé"
    
    total_revenus = revenus_engagement + revenus_masterclass + revenus_premium_role
    
    mes_messages = Message.objects.filter(destinataire=request.user).order_by('-date_envoi')

    if request.method == 'POST':
        # Programmation d'une nouvelle Masterclass
        titre = request.POST.get('titre')
        date_heure = request.POST.get('date_heure')
        url_zoom = request.POST.get('url_zoom')
        description = request.POST.get('description')
        duree = request.POST.get('duree_minutes', 60)
        capacite = request.POST.get('capacite_max', 20)
        
        # Date limite d'inscription (par défaut 2h avant le live)
        from django.utils.dateparse import parse_datetime
        dt_heure = parse_datetime(date_heure)
        if dt_heure:
            dt_limite = dt_heure - timedelta(hours=2)
        else:
            dt_limite = None
        
        ZoomMeeting.objects.create(
            chef=request.user,
            titre=titre,
            date_heure=date_heure,
            date_limite_inscription=dt_limite,
            url_zoom=url_zoom,
            description=description,
            duree_minutes=duree,
            capacite_max=capacite
        )
        messages.success(request, f"La Masterclass '{titre}' a été programmée. Inscriptions ouvertes jusqu'à 2h avant le live.")
        return redirect('accounts:chef_dashboard')

    return render(request, 'accounts/chef_dashboard.html', {
        'recettes': mes_recettes,
        'messages_recus': mes_messages,
        'planning': mon_planning,
        'total_likes': total_likes,
        'total_shares': total_shares,
        'revenus': total_revenus,
        'revenus_engagement': revenus_engagement,
        'revenus_masterclass': revenus_masterclass,
        'revenus_premium': revenus_premium_role,
        'nb_influences': users_premium_influenced
    })

@login_required
def send_message(request, chef_id):
    """
    Envoie un message privé à un chef (Réservé Premium).
    """
    destinataire = get_object_or_404(User, pk=chef_id)
    
    # Vérification permission Premium
    if not request.user.is_premium:
        messages.error(request, "Vous devez être Premium pour contacter les chefs.")
        return redirect('accounts:public_profile', username=destinataire.username)
    
    if request.method == 'POST':
        sujet = request.POST.get('sujet', '').strip()
        contenu = request.POST.get('contenu', '').strip()
        
        if not contenu:
            messages.error(request, "Le message ne peut pas être vide.")
            return redirect('accounts:public_profile', username=destinataire.username)
        
        message_text = f"{sujet}\n\n{contenu}" if sujet else contenu
        Message.objects.create(
            expediteur=request.user,
            destinataire=destinataire,
            texte=message_text,
            type_message='texte'
        )
        messages.success(request, f"Message envoyé à {destinataire.username}!")
        return redirect('accounts:public_profile', username=destinataire.username)
    
    return redirect('accounts:public_profile', username=destinataire.username)

def user_profile_public(request, username):
    """
    Vue pour afficher le profil public d'un utilisateur
    """
    user_profile = get_object_or_404(User, username=username)
    recettes = user_profile.recettes.filter(est_publique=True).order_by('-date_creation')
    
    # Vérifier si l'utilisateur connecté suit ce profil
    is_following = False
    if request.user.is_authenticated:
        is_following = Suivi.objects.filter(suiveur=request.user, suivi=user_profile).exists()
    
    return render(request, 'accounts/public_profile.html', {
        'user_profile': user_profile,
        'recettes': recettes,
        'is_following': is_following,
        'followers_count': user_profile.followers.count(),
        'following_count': user_profile.following.count()
    })

def register_view(request):
    """
    Vue de création de compte avec sélection des régimes
    """
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            
            # Ajouter les régimes sélectionnés
            regimes = form.cleaned_data.get('regimes')
            if regimes:
                user.regimes.set(regimes)
            
            login(request, user)
            messages.success(request, f"Bienvenue {user.username} ! Tes régimes ont été sauvegardés.")
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile_view(request):
    """
    Vue d'affichage et modification du profil + régimes
    """
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            user = form.save()
            
            # Sauvegarder les régimes
            regimes = form.cleaned_data.get('regimes')
            if regimes is not None:
                user.regimes.set(regimes)
            
            messages.success(request, "Ton profil a été mis à jour !")
            return redirect('accounts:profile')
    else:
        form = CustomUserChangeForm(instance=request.user)
    
    return render(request, 'accounts/profile.html', {'form': form})

@admin_required
def admin_dashboard(request):
    """
    Tableau de bord administrateur : Gestion globale des utilisateurs, recettes, abonnements, modération.
    """
    # Statistiques générales
    total_users = User.objects.count()
    total_recipes = Recette.objects.count()
    total_premium = User.objects.filter(is_premium=True).count()
    total_chefs = User.objects.filter(is_chef=True, is_admin=False).count()
    total_verified_chefs = User.objects.filter(is_chef=True, is_verified=True, is_admin=False).count()
    total_posts = Post.objects.count()
    total_comments = Commentaire.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    banned_users = total_users - active_users
    public_recipes = Recette.objects.filter(est_publique=True).count()
    private_recipes = total_recipes - public_recipes
    
    # Gestion interne sur le dashboard
    dashboard_users = User.objects.order_by('-date_joined')[:8]
    dashboard_recipes = Recette.objects.order_by('-date_creation')[:8]

    # Abonnements actifs
    active_subscriptions = Abonnement.objects.filter(statut='actif')
    
    # Gestion des filtres et recherche
    user_search = request.GET.get('user_search', '')
    user_filter = request.GET.get('user_filter', 'all')
    recipe_search = request.GET.get('recipe_search', '')
    recipe_filter = request.GET.get('recipe_filter', 'all')
    
    # Filtrage utilisateurs avec annotations pour le score/historique
    from django.db.models import Count, Avg
    dashboard_users_query = User.objects.annotate(
        recipe_count=Count('recettes', distinct=True),
        like_count=Count('likes', distinct=True),
        post_count=Count('posts', distinct=True)
    )
    
    if user_search:
        dashboard_users_query = dashboard_users_query.filter(
            Q(username__icontains=user_search) | 
            Q(email__icontains=user_search)
        )
    
    if user_filter == 'active':
        dashboard_users_query = dashboard_users_query.filter(is_active=True)
    elif user_filter == 'banned':
        dashboard_users_query = dashboard_users_query.filter(is_active=False)
    elif user_filter == 'premium':
        dashboard_users_query = dashboard_users_query.filter(is_premium=True)
    elif user_filter == 'chefs':
        dashboard_users_query = dashboard_users_query.filter(is_chef=True, is_admin=False)
    
    dashboard_users = dashboard_users_query.order_by('-date_joined')[:10]
    
    # Filtrage recettes
    dashboard_recipes_query = Recette.objects.all()
    if recipe_search:
        dashboard_recipes_query = dashboard_recipes_query.filter(
            Q(titre__icontains=recipe_search) |
            Q(auteur__username__icontains=recipe_search)
        )
    
    if recipe_filter == 'public':
        dashboard_recipes_query = dashboard_recipes_query.filter(est_publique=True)
    elif recipe_filter == 'private':
        dashboard_recipes_query = dashboard_recipes_query.filter(est_publique=False)
    
    dashboard_recipes = dashboard_recipes_query.order_by('-date_creation')[:10]
    
    # Historique des actions récentes
    recent_actions = AdminAction.objects.select_related('admin', 'target_user').order_by('-timestamp')[:10]
    
    return render(request, 'accounts/admin_dashboard.html', {
        'total_users': total_users,
        'total_recipes': total_recipes,
        'total_premium': total_premium,
        'total_chefs': total_chefs,
        'total_verified_chefs': total_verified_chefs,
        'total_posts': total_posts,
        'total_comments': total_comments,
        'active_users': active_users,
        'banned_users': banned_users,
        'public_recipes': public_recipes,
        'private_recipes': private_recipes,
        'dashboard_users': dashboard_users,
        'dashboard_recipes': dashboard_recipes,
        'user_search': user_search,
        'user_filter': user_filter,
        'recipe_search': recipe_search,
        'recipe_filter': recipe_filter,
        'recent_actions': recent_actions,
    })



@login_required
def unread_message_count(request):
    """
    Retourne le nombre de messages non lus (Messages + DirectPosts).
    """
    from apps.community.models import DirectPost
    
    unread_messages = Message.objects.filter(destinataire=request.user, lu=False).count()
    unread_posts = DirectPost.objects.filter(destinataire=request.user, vu=False).count()
    total_unread = unread_messages + unread_posts
    
    return JsonResponse({'unread_count': total_unread})

@login_required
def get_recent_conversations(request):
    """
    Récupère les 5 dernières conversations avec le dernier message pour le widget flottant.
    """
    from apps.community.models import DirectPost
    
    # Récupérer les messages (envoyés ou reçus)
    messages_list = Message.objects.filter(
        Q(expediteur=request.user) | Q(destinataire=request.user)
    ).order_by('-date_envoi')
    
    # Récupérer les DirectPosts
    posts = DirectPost.objects.filter(
        Q(expediteur=request.user) | Q(destinataire=request.user)
    ).order_by('-date_envoi')
    
    contacts = {}
    
    # Traiter les messages
    for m in messages_list:
        other_user = m.destinataire if m.expediteur == request.user else m.expediteur
        if other_user.id not in contacts:
            contacts[other_user.id] = {
                'username': other_user.username,
                'avatar': other_user.avatar.url if other_user.avatar else f"https://ui-avatars.com/api/?name={other_user.username}",
                'last_message': m.texte[:40] + '...' if m.texte and len(m.texte) > 40 else (m.texte or "Message audio/recette"),
                'date': m.date_envoi,
                'unread': not m.lu if m.destinataire == request.user else False
            }
            
    # Traiter les DirectPosts (si plus récents)
    for p in posts:
        other_user = p.destinataire if p.expediteur == request.user else p.expediteur
        if other_user.id not in contacts or p.date_envoi > contacts[other_user.id]['date']:
            contacts[other_user.id] = {
                'username': other_user.username,
                'avatar': other_user.avatar.url if other_user.avatar else f"https://ui-avatars.com/api/?name={other_user.username}",
                'last_message': "📷 Photo partagée",
                'date': p.date_envoi,
                'unread': not p.vu if p.destinataire == request.user else False
            }
            
    # Trier par date et prendre les 5 premiers
    sorted_contacts = sorted(contacts.values(), key=lambda x: x['date'], reverse=True)[:5]
    
    return JsonResponse({'conversations': sorted_contacts})

@admin_required
def admin_users(request):
    """
    Vue pour gérer les utilisateurs (admin seulement).
    """
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'accounts/admin_users.html', {
        'users': users,
        'total_users': users.count(),
    })

@admin_required
def admin_recipes(request):
    """
    Vue pour gérer les recettes (admin seulement).
    """
    recipes = Recette.objects.all().order_by('-date_creation')
    return render(request, 'accounts/admin_recipes.html', {
        'recipes': recipes,
        'total_recipes': recipes.count(),
    })

# Actions Admin pour les Utilisateurs
@admin_required
def admin_toggle_chef(request, user_id):
    """
    Toggle le statut chef d'un utilisateur (admin seulement).
    """
    user = get_object_or_404(User, id=user_id)
    
    # Un admin ne peut pas être chef
    if user.is_admin:
        messages.error(request, "Un administrateur ne peut pas être chef cuisinier.")
        return redirect('accounts:admin_users')
    
    old_status = user.is_chef
    user.is_chef = not user.is_chef
    user.save()
    
    # Enregistrer l'action
    action_type = 'user_promote_chef' if user.is_chef else 'user_demote_chef'
    AdminAction.objects.create(
        admin=request.user,
        action_type=action_type,
        target_user=user,
        description=f"{'Promotion' if user.is_chef else 'Rétrogradation'} de {user.username} au rang de chef"
    )
    
    status = "activé" if user.is_chef else "désactivé"
    messages.success(request, f"Statut chef {status} pour {user.username}.")
    return redirect('accounts:admin_users')

@admin_required
def admin_toggle_verified(request, user_id):
    """
    Toggle le statut vérifié (certifié) d'un utilisateur (admin seulement).
    """
    user = get_object_or_404(User, id=user_id)
    
    # Seuls les chefs peuvent être certifiés
    if not user.is_chef:
        messages.error(request, "Seul un chef peut être certifié.")
        return redirect('accounts:admin_users')
    
    old_status = user.is_verified
    user.is_verified = not user.is_verified
    user.save()
    
    # Enregistrer l'action
    action_type = 'user_verify_chef' if user.is_verified else 'user_unverify_chef'
    AdminAction.objects.create(
        admin=request.user,
        action_type=action_type,
        target_user=user,
        description=f"{'Certification' if user.is_verified else 'Décertification'} du chef {user.username}"
    )
    
    status = "certifié" if user.is_verified else "décertifié"
    messages.success(request, f"Chef {status} : {user.username}.")
    return redirect('accounts:admin_users')

@admin_required
def admin_toggle_active(request, user_id):
    """
    Toggle le statut actif (ban/unban) d'un utilisateur (admin seulement).
    """
    user = get_object_or_404(User, id=user_id)
    
    # Un admin ne peut pas se bannir lui-même
    if user == request.user:
        messages.error(request, "Vous ne pouvez pas vous bannir vous-même.")
        return redirect('accounts:admin_users')
    
    old_status = user.is_active
    user.is_active = not user.is_active
    user.save()
    
    # Enregistrer l'action
    action_type = 'user_ban' if not user.is_active else 'user_unban'
    AdminAction.objects.create(
        admin=request.user,
        action_type=action_type,
        target_user=user,
        description=f"{'Bannissement' if not user.is_active else 'Débannissement'} de {user.username}"
    )
    
    status = "activé" if user.is_active else "banni"
    messages.success(request, f"Utilisateur {status} : {user.username}.")
    return redirect('accounts:admin_users')

@admin_required
def admin_toggle_premium(request, user_id):
    """
    Toggle le statut premium d'un utilisateur (admin seulement).
    """
    user = get_object_or_404(User, id=user_id)
    
    old_status = user.is_premium
    user.is_premium = not user.is_premium
    user.save()
    
    # Enregistrer l'action
    action_type = 'user_premium_grant' if user.is_premium else 'user_premium_revoke'
    AdminAction.objects.create(
        admin=request.user,
        action_type=action_type,
        target_user=user,
        description=f"{'Attribution' if user.is_premium else 'Révocation'} du statut Premium pour {user.username}"
    )
    
    status = "activé" if user.is_premium else "désactivé"
    messages.success(request, f"Statut premium {status} pour {user.username}.")
    return redirect('accounts:admin_users')

# Actions Admin pour les Recettes
@admin_required
def admin_delete_recipe(request, recipe_id):
    """
    Supprimer une recette (admin seulement).
    """
    recipe = get_object_or_404(Recette, id=recipe_id)
    recipe_title = recipe.titre
    recipe_author = recipe.auteur.username
    
    # Enregistrer l'action avant suppression
    AdminAction.objects.create(
        admin=request.user,
        action_type='recipe_delete',
        target_user=recipe.auteur,
        target_recipe=recipe,
        description=f"Suppression de la recette '{recipe_title}' de {recipe_author}"
    )
    
    recipe.delete()
    
    messages.success(request, f"Recette '{recipe_title}' supprimée.")
    return redirect('accounts:admin_recipes')

@admin_required
def admin_toggle_recipe_public(request, recipe_id):
    """
    Toggle la visibilité publique d'une recette (admin seulement).
    """
    recipe = get_object_or_404(Recette, id=recipe_id)
    
    old_status = recipe.est_publique
    recipe.est_publique = not recipe.est_publique
    recipe.save()
    
    # Enregistrer l'action
    action_type = 'recipe_publish' if recipe.est_publique else 'recipe_unpublish'
    AdminAction.objects.create(
        admin=request.user,
        action_type=action_type,
        target_user=recipe.auteur,
        target_recipe=recipe,
        description=f"{'Publication' if recipe.est_publique else 'Dépublication'} de la recette '{recipe.titre}'"
    )
    
    status = "rendue publique" if recipe.est_publique else "rendue privée"
    messages.success(request, f"Recette '{recipe.titre}' {status}.")
    return redirect('accounts:admin_recipes')

@login_required
def get_notifications(request):
    """API pour récupérer les dernières notifications."""
    notifs = request.user.notifications.all()[:10]
    unread_count = request.user.notifications.filter(lu=False).count()
    
    data = []
    for n in notifs:
        data.append({
            'id': n.id,
            'titre': n.titre,
            'message': n.message,
            'type': n.type_notif,
            'date': n.date_creation.strftime("%d/%m %H:%M"),
            'lu': n.lu,
            'lien': n.lien
        })
    
    return JsonResponse({'notifications': data, 'unread_count': unread_count})

@login_required
def mark_notifs_read(request):
    """API pour marquer toutes les notifications comme lues."""
    request.user.notifications.filter(lu=False).update(lu=True)
    return JsonResponse({'status': 'ok'})

@login_required
def user_archives(request):
    """Affiche les recettes et les actualités archivées (favoris) de l'utilisateur."""
    from apps.community.models import Favori, FavoriNews
    
    recettes_archivees = Favori.objects.filter(utilisateur=request.user).select_related('recette')
    news_archivees = FavoriNews.objects.filter(utilisateur=request.user).select_related('article')
    
    return render(request, 'accounts/archives.html', {
        'recettes': [f.recette for f in recettes_archivees],
        'news': [f.article for f in news_archivees]
    })

@login_required
def toggle_archive_chat(request, user_id):
    """Archive ou désarchive un contact."""
    target_user = get_object_or_404(User, id=user_id)
    if target_user in request.user.conversations_archivees.all():
        request.user.conversations_archivees.remove(target_user)
        messages.success(request, f"Conversation avec {target_user.username} désarchivée.")
    else:
        request.user.conversations_archivees.add(target_user)
        messages.success(request, f"Conversation avec {target_user.username} archivée.")
    return redirect('accounts:messages')