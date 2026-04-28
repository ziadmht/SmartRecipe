from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Regime
from apps.accounts.models import User, ZoomMeeting
from datetime import date, timedelta

def premium_home(request):
    """Page de présentation (Landing) pour les non-premium, ou redirection vers dashboard."""
    if request.user.is_authenticated and request.user.is_premium:
        return redirect('premium:dashboard')
    return render(request, 'premium/premium_home.html')

from django.utils import timezone
from datetime import date, timedelta

@login_required
def premium_dashboard(request):
    """Tableau de bord Premium avec gestion des expirations et renouvellement."""
    if not request.user.is_premium:
        return redirect('premium:home')
    
    # --- LOGIQUE DE GESTION DES EXPIRATIONS ---
    today = date.today()
    
    # 1. Vérifier si l'abonnement est arrivé à échéance
    if request.user.premium_until and request.user.premium_until <= today:
        # Récupérer le dernier abonnement actif
        last_sub = Abonnement.objects.filter(utilisateur=request.user, statut='actif').last()
        
        if last_sub and not last_sub.date_annulation:
            # SIMULATION RENOUVELLEMENT AUTOMATIQUE
            # On prolonge d'un mois (30 jours)
            request.user.premium_until = today + timedelta(days=30)
            request.user.save()
            
            # On crée une nouvelle entrée d'abonnement pour l'historique/facturation
            Abonnement.objects.create(
                utilisateur=request.user,
                type_abonnement=last_sub.type_abonnement,
                date_debut=today,
                date_fin=today + timedelta(days=30),
                statut='actif'
            )
            messages.success(request, f"Votre abonnement {last_sub.get_type_abonnement_display()} a été renouvelé automatiquement pour un mois ! ✅")
        else:
            # STOPPER L'ABONNEMENT
            request.user.is_premium = False
            request.user.save()
            
            if last_sub:
                last_sub.statut = 'expire'
                last_sub.save()
                
            messages.warning(request, "Votre abonnement est arrivé à expiration. Les services ont été suspendus.")
            return redirect('premium:home')
    # ------------------------------------------

    # Logique Masterclass : On veut les sessions programmées ET celles en direct
    from django.db.models import Q
    all_active_lives = ZoomMeeting.objects.filter(
        Q(statut='live') | Q(statut='planned', date_heure__gte=timezone.now() - timedelta(hours=3))
    ).exclude(statut='finished').order_by('date_heure')
    
    # Mes inscriptions OU Mes propres sessions (si je suis chef)
    enrolled_lives = all_active_lives.filter(Q(participants=request.user) | Q(chef=request.user)).distinct()
    
    # Masterclass disponibles (où je ne suis pas encore inscrit et pas le chef)
    available_lives = all_active_lives.exclude(participants=request.user).exclude(chef=request.user)
    
    # Recettes Premium (Exclusivités Master / VIP)
    from apps.recipes.models import Recette
    premium_recipes = Recette.objects.filter(
        est_publique=True,
        niveau_requis__in=['sante', 'vip', 'master']
    ).order_by('-date_creation')[:6]
    
    # Suivis
    followed_chefs = request.user.following.filter(is_chef=True)
    
    # --- LOGIQUE NOTIFICATIONS SESSIONS ---
    from apps.accounts.models import Notification
    approaching_sessions = enrolled_lives.filter(
        statut='planned',
        date_heure__lte=timezone.now() + timedelta(hours=1),
        date_heure__gte=timezone.now()
    )
    for session in approaching_sessions:
        # Notifier l'utilisateur
        if not Notification.objects.filter(destinataire=request.user, titre__contains=session.titre).exists():
            Notification.objects.create(
                destinataire=request.user,
                titre=f"⏰ Votre Masterclass '{session.titre}' commence bientôt !",
                message=f"Préparez vos ustensiles ! Le cours commence à {session.date_heure|date:'H:i'}.",
                type_notif='session_alert',
                lien=f"/premium/dashboard/"
            )
        
        # Notifier le Chef
        if not Notification.objects.filter(destinataire=session.chef, titre__contains=session.titre).exists():
            Notification.objects.create(
                destinataire=session.chef,
                titre=f"🚀 Chef, votre Masterclass '{session.titre}' est imminente !",
                message=f"Il est temps de préparer votre plan de travail. Début à {session.date_heure|date:'H:i'}.",
                type_notif='session_alert',
                lien=f"/compte/chef-dashboard/"
            )
    # ------------------------------------------

    # Autres chefs suggérés
    suggested_chefs = User.objects.filter(is_chef=True).exclude(
        id__in=followed_chefs.values_list('id', flat=True)
    ).exclude(id=request.user.id)[:4]

    return render(request, 'premium/premium_dashboard.html', {
        'available_lives': available_lives,
        'enrolled_lives': enrolled_lives,
        'followed_chefs': followed_chefs,
        'suggested_chefs': suggested_chefs,
        'premium_recipes': premium_recipes
    })

@login_required
def toggle_enrollment(request, meeting_id):
    """S'inscrire ou se désinscrire d'un cours en direct."""
    meeting = get_object_or_404(ZoomMeeting, id=meeting_id)
    
    if not request.user.is_premium:
        messages.error(request, "Accès réservé aux membres Premium.")
        return redirect('premium:home')
    
    if request.user in meeting.participants.all():
        meeting.participants.remove(request.user)
        messages.info(request, f"Vous vous êtes désinscrit de : {meeting.titre}")
    else:
        if meeting.participants.count() >= meeting.capacite_max:
            messages.error(request, "Désolé, cette session est complète.")
        else:
            meeting.participants.add(request.user)
            messages.success(request, f"Inscription confirmée pour : {meeting.titre} !")
            
    return redirect('premium:dashboard')

def regimes(request):
    all_regimes = Regime.objects.all()
    return render(request, 'premium/regimes.html', {'regimes': all_regimes})

@login_required
def subscribe(request):
    """Étape 1 : Choix du plan et simulation de paiement."""
    plan_type = request.GET.get('plan', 'sante')
    
    plans_info = {
        'sante': {'price': '9.90', 'name': 'Pack Santé+'},
        'vip': {'price': '19.90', 'name': 'Chef VIP'},
        'master': {'price': '29.90', 'name': 'Master Class'},
    }
    
    info = plans_info.get(plan_type, plans_info['sante'])
    price = info['price']
    plan_name = info['name']

    if request.method == 'POST':
        # Simulation de traitement de paiement
        from .models import Abonnement
        
        # Par défaut 30 jours pour la simulation
        end_date = date.today() + timedelta(days=30)
        
        # On active le statut premium sur l'utilisateur
        request.user.is_premium = True
        request.user.premium_until = end_date
        request.user.save()
        
        # On enregistre l'historique dans Abonnement
        Abonnement.objects.create(
            utilisateur=request.user,
            type_abonnement=plan_type,
            date_fin=end_date,
            statut='actif'
        )
        
        messages.success(request, f"Félicitations ! Votre abonnement {plan_name} est désormais actif.")
        return redirect('premium:dashboard')

    return render(request, 'premium/payment.html', {
        'plan_type': plan_type,
        'price': price,
        'plan_name': plan_name
    })

@login_required
def cancel_subscription(request):
    """Désactivation de l'abonnement premium."""
    if request.method == 'POST':
        request.user.is_premium = False
        request.user.save()
        
        # On met à jour le dernier abonnement actif
        from .models import Abonnement
        last_sub = Abonnement.objects.filter(utilisateur=request.user, statut='actif').last()
        if last_sub:
            last_sub.statut = 'annule'
            last_sub.save()
            
        messages.warning(request, "Votre abonnement a été annulé. Vous n'aurez plus accès aux avantages Premium.")
        return redirect('premium:home')
    return redirect('premium:dashboard')