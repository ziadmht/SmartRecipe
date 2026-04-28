from django import forms
from .models import Post, DirectPost


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['image', 'legende', 'recette_liee']
        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'form-control rounded-pill', 
                'required': True, 
                'accept': 'image/*'
            }),
            'legende': forms.Textarea(attrs={'class': 'form-control rounded-4', 'rows': 3, 'placeholder': 'Partagez votre experience...'}),
            'recette_liee': forms.Select(attrs={'class': 'form-select rounded-pill'}),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if not image:
            raise forms.ValidationError("Une photo est obligatoire pour publier un post.")
        return image


class DirectPostForm(forms.ModelForm):
    class Meta:
        model = DirectPost
        fields = ['image', 'legende', 'recette_liee']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control rounded-pill'}),
            'legende': forms.Textarea(attrs={'class': 'form-control rounded-4', 'rows': 3}),
            'recette_liee': forms.Select(attrs={'class': 'form-select rounded-pill'}),
        }
