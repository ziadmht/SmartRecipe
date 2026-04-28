# apps/recipes/validators.py - Validateurs métier pour les recettes

from apps.premium.models import Regime

def validate_ingredients_vs_regimes(ingredients_text, regimes):
    """
    Vérifie que les ingrédients d'une recette sont compatibles avec les régimes sélectionnés.
    
    Args:
        ingredients_text: Texte des ingrédients (une par ligne)
        regimes: QuerySet ou liste des régimes sélectionnés
    
    Returns:
        tuple: (is_valid, conflicting_ingredients)
            - is_valid: bool
            - conflicting_ingredients: dict{regime: [conflicting_ingredients]}
    """
    if not regimes:
        return True, {}
    
    # Parser les ingrédients
    ingredients = [i.strip().lower() for i in ingredients_text.split('\n') if i.strip()]
    
    conflicts = {}
    
    for regime in regimes:
        forbidden_ingredients = [
            f.strip().lower() for f in regime.ingredients_a_eviter.split('\n') if f.strip()
        ]
        
        # Chercher les conflits
        conflicting = []
        for ingredient in ingredients:
            for forbidden in forbidden_ingredients:
                if forbidden in ingredient or ingredient in forbidden:
                    conflicting.append(ingredient)
        
        if conflicting:
            conflicts[regime.nom] = list(set(conflicting))
    
    is_valid = len(conflicts) == 0
    return is_valid, conflicts

def get_compatible_regimes(ingredients_text):
    """
    Retourne la liste des régimes compatibles avec les ingrédients donnés.
    
    Args:
        ingredients_text: Texte des ingrédients (une par ligne)
    
    Returns:
        QuerySet: Régimes compatibles
    """
    regimes = Regime.objects.all()
    ingredients = [i.strip().lower() for i in ingredients_text.split('\n') if i.strip()]
    
    compatible_regimes = []
    
    for regime in regimes:
        forbidden_ingredients = [
            f.strip().lower() for f in regime.ingredients_a_eviter.split('\n') if f.strip()
        ]
        
        is_compatible = True
        for ingredient in ingredients:
            for forbidden in forbidden_ingredients:
                if forbidden in ingredient or ingredient in forbidden:
                    is_compatible = False
                    break
            if not is_compatible:
                break
        
        if is_compatible:
            compatible_regimes.append(regime)
    
    return Regime.objects.filter(id__in=[r.id for r in compatible_regimes])
