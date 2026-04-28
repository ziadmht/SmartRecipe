from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    # Inscription
    path('register/', views.register_view, name='register'),
    
    # Login / Logout (Django gère ça tout seul !)
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    
    # Profil
    path('profile/', views.profile_view, name='profile'),
    path('chef-dashboard/', views.chef_dashboard, name='chef_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-users/', views.admin_users, name='admin_users'),
    path('admin-recipes/', views.admin_recipes, name='admin_recipes'),
    path('admin-toggle-chef/<int:user_id>/', views.admin_toggle_chef, name='admin_toggle_chef'),
    path('admin-toggle-verified/<int:user_id>/', views.admin_toggle_verified, name='admin_toggle_verified'),
    path('admin-toggle-active/<int:user_id>/', views.admin_toggle_active, name='admin_toggle_active'),
    path('admin-toggle-premium/<int:user_id>/', views.admin_toggle_premium, name='admin_toggle_premium'),
    path('admin-delete-recipe/<int:recipe_id>/', views.admin_delete_recipe, name='admin_delete_recipe'),
    path('admin-toggle-recipe-public/<int:recipe_id>/', views.admin_toggle_recipe_public, name='admin_toggle_recipe_public'),
    path('messages/', views.messages_view, name='messages'),
    path('unread-count/', views.unread_message_count, name='unread_count'),
    path('get-recent-conversations/', views.get_recent_conversations, name='get_recent_conversations'),
    path('masterclass/register/<int:meeting_id>/', views.register_for_meeting, name='register_for_meeting'),
    path('masterclass/toggle-status/<int:meeting_id>/<str:action>/', views.toggle_meeting_status, name='toggle_meeting_status'),
    path('send-direct-message/<int:recipient_id>/', views.send_direct_message, name='send_direct_message'),
    path('share-recipe/<int:recipe_id>/', views.share_recipe_message, name='share_recipe_message'),
    path('toggle-follow/<int:user_id>/', views.toggle_follow, name='toggle_follow'),
    path('utilisateur/<str:username>/', views.user_profile_public, name='public_profile'),
    path('contact/<int:chef_id>/', views.send_message, name='send_message'),
    path('login-redirect/', views.login_success_redirect, name='login_redirect'),
    path('messages/archive/<int:user_id>/', views.toggle_archive_chat, name='toggle_archive_chat'),
    path('notifications/', views.get_notifications, name='get_notifications'),
    path('notifications/read/', views.mark_notifs_read, name='mark_notifs_read'),
    path('archives/', views.user_archives, name='user_archives'),
]
