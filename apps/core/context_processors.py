from django.utils import timezone
from datetime import timedelta
from apps.accounts.models import Notification, ZoomMeeting
from django.db.models import Q

def global_notifications(request):
    """
    Système d'Alerte Global : 
    Vérifie les sessions imminentes et injecte les notifications non lues 
    sur chaque page chargée.
    """
    if not request.user.is_authenticated:
        return {}

    # 1. Alerte pour les sessions qui commencent dans moins d'une heure
    approaching_sessions = ZoomMeeting.objects.filter(
        (Q(participants=request.user) | Q(chef=request.user)),
        statut='planned',
        date_heure__lte=timezone.now() + timedelta(hours=1),
        date_heure__gte=timezone.now()
    ).distinct()

    for session in approaching_sessions:
        # Créer notification si elle n'existe pas déjà
        notif_exists = Notification.objects.filter(
            destinataire=request.user, 
            titre__contains=session.titre
        ).exists()
        
        if not notif_exists:
            Notification.objects.create(
                destinataire=request.user,
                titre=f"⏰ Session imminente : {session.titre}",
                message=f"Le cours commence à {session.date_heure|date:'H:i'}. Préparez-vous !",
                type_notif='session_alert',
                lien=f"/premium/dashboard/" if not request.user.is_chef else f"/compte/chef-dashboard/"
            )

    # 2. Récupérer les notifications non lues pour l'UI
    unread_notifs = request.user.notifications.filter(lu=False).order_by('-date_creation')
    
    return {
        'global_unread_count': unread_notifs.count(),
        'recent_notifications': unread_notifs[:5]
    }
