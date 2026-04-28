from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User, Message
from apps.premium.models import Regime

class CustomUserCreationForm(UserCreationForm):
    """
    Formulaire d'inscription avec sélection de régimes
    """
    regimes = forms.ModelMultipleChoiceField(
        queryset=Regime.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Mes régimes alimentaires 🥗"
    )
    
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'regimes')

class CustomUserChangeForm(UserChangeForm):
    """
    Formulaire de modification de profil + régimes
    """
    regimes = forms.ModelMultipleChoiceField(
        queryset=Regime.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Mes régimes alimentaires"
    )
    
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'avatar', 'bio', 'date_of_birth', 'regimes')

class MessageForm(forms.ModelForm):
    """
    Formulaire pour envoyer des messages (texte, audio, emoji)
    """
    class Meta:
        model = Message
        fields = ['texte', 'vocal', 'emoji']
        widgets = {
            'texte': forms.Textarea(attrs={
                'class': 'form-control rounded-4',
                'rows': 3,
                'placeholder': 'Écrivez un message...',
                'style': 'resize: none;'
            }),
            'vocal': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'audio/mpeg,audio/wav,audio/m4a',
            }),
            'emoji': forms.TextInput(attrs={
                'class': 'form-control rounded-pill',
                'placeholder': 'Ajouter emoji',
                'maxlength': '10',
                'style': 'font-size: 1.5rem;'
            })
        }
