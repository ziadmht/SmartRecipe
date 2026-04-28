from django.urls import path
from . import views

app_name = 'recipes'

urlpatterns = [
    # Pages principales
    path('decouvrir/', views.recipe_list, name='list'),
    path('mes-recettes/', views.my_recipes, name='my_recipes'),
    
    # CRUD
    path('creer/', views.recipe_create, name='create'),
    path('<int:pk>/', views.recipe_detail, name='detail'),
    path('<int:pk>/modifier/', views.recipe_update, name='update'),
    path('<int:pk>/supprimer/', views.recipe_delete, name='delete'),
    path('<int:recipe_id>/republier/', views.republish_recipe, name='republish'),
]
