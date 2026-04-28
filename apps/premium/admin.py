from django.contrib import admin
from .models import Regime, Abonnement

@admin.register(Regime)
class RegimeAdmin(admin.ModelAdmin):
    list_display = ('icone', 'nom')

@admin.register(Abonnement)
class AbonnementAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'type_abonnement', 'statut', 'date_fin')
    list_filter = ('statut', 'type_abonnement')
