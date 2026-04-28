from django.contrib import admin
from .models import TypeRecette, CategorieRecette, Recette

@admin.register(TypeRecette)
class TypeRecetteAdmin(admin.ModelAdmin):
    list_display = ('icone', 'nom', 'ordre')
    list_editable = ('ordre',)
    search_fields = ('nom',)

@admin.register(CategorieRecette)
class CategorieRecetteAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)

@admin.register(Recette)
class RecetteAdmin(admin.ModelAdmin):
    list_display = ('titre', 'auteur', 'difficulte', 'cout', 'temps_total_display', 'est_publique', 'date_creation')
    list_filter = ('est_publique', 'difficulte', 'cout', 'types', 'categories', 'date_creation')
    search_fields = ('titre', 'description_courte', 'auteur__username')
    filter_horizontal = ('types', 'categories', 'regimes_compatibles')
    
    fieldsets = (
        ('Informations générales', {'fields': ('auteur', 'titre', 'description_courte', 'image')}),
        ('Contenu', {'fields': ('ingredients', 'etapes')}),
        ('Métadonnées', {'fields': ('temps_preparation', 'temps_cuisson', 'difficulte', 'cout', 'nb_personnes')}),
        ('Classification', {'fields': ('types', 'categories', 'regimes_compatibles')}),
        ('Visibilité', {'fields': ('est_publique',)}),
    )
    readonly_fields = ('date_creation', 'date_modification')

    def temps_total_display(self, obj):
        return f"{obj.temps_total} min"
    temps_total_display.short_description = "Temps total"
