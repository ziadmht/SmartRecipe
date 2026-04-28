from django import forms
from .models import Recette

class RecetteForm(forms.ModelForm):
    class Meta:
        model = Recette
        fields = [
            'titre', 'description_courte', 'ingredients', 'etapes', 
            'temps_preparation', 'temps_cuisson', 'difficulte', 'cout', 
            'nb_personnes', 'image', 'video_url', 'types', 'categories', 
            'regimes_compatibles', 'est_publique', 'niveau_requis'
        ]
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control rounded-pill', 'placeholder': 'Ex: Lasagnes à la Bolognaise'}),
            'description_courte': forms.Textarea(attrs={'class': 'form-control rounded-4', 'rows': 2, 'placeholder': 'Bref résumé de la recette...'}),
            'ingredients': forms.Textarea(attrs={'class': 'form-control rounded-4', 'rows': 5, 'placeholder': 'Un ingrédient par ligne...'}),
            'etapes': forms.Textarea(attrs={'class': 'form-control rounded-4', 'rows': 8, 'placeholder': 'Une étape par ligne...'}),
            'temps_preparation': forms.NumberInput(attrs={'class': 'form-control rounded-pill'}),
            'temps_cuisson': forms.NumberInput(attrs={'class': 'form-control rounded-pill'}),
            'difficulte': forms.Select(attrs={'class': 'form-select rounded-pill'}),
            'cout': forms.Select(attrs={'class': 'form-select rounded-pill'}),
            'nb_personnes': forms.NumberInput(attrs={'class': 'form-control rounded-pill'}),
            'image': forms.FileInput(attrs={'class': 'form-control rounded-pill'}),
            'video_url': forms.URLInput(attrs={'class': 'form-control rounded-pill', 'placeholder': 'Lien YouTube ou Vimeo...'}),
            'types': forms.SelectMultiple(attrs={'class': 'form-select rounded-4'}),
            'categories': forms.SelectMultiple(attrs={'class': 'form-select rounded-4'}),
            'regimes_compatibles': forms.SelectMultiple(attrs={'class': 'form-select rounded-4'}),
            'est_publique': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'niveau_requis': forms.Select(attrs={'class': 'form-select rounded-pill'}),
        }
