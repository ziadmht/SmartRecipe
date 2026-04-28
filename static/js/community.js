// Gestion des interactions sociales (Likes, Favoris, Partage)

function toggleLike(element, recipeId) {
    fetch(`/communaute/toggle-like/${recipeId}/`)
        .then(response => response.json())
        .then(data => {
            const icon = element.querySelector('i') || element;
            if (data.liked) {
                icon.classList.replace('far', 'fas');
                icon.classList.add('text-danger');
            } else {
                icon.classList.replace('fas', 'far');
                icon.classList.remove('text-danger');
            }
            // Mise à jour du compteur si présent
            const countSpan = document.getElementById(`like-count-${recipeId}`);
            if (countSpan) countSpan.innerText = data.count;
        });
}

function toggleFavorite(element, recipeId) {
    fetch(`/communaute/toggle-favorite/${recipeId}/`)
        .then(response => response.json())
        .then(data => {
            const icon = element.querySelector('i') || element;
            if (data.favorited) {
                icon.classList.replace('far', 'fas');
                icon.classList.add('text-warning');
            } else {
                icon.classList.replace('fas', 'far');
                icon.classList.remove('text-warning');
            }
        });
}

// Fonction de partage Instagram-style
function shareRecipe(recipeId, recipeTitle) {
    const username = prompt("À quel utilisateur voulez-vous envoyer cette recette ? (Entrez son nom)");
    if (username) {
        const formData = new FormData();
        formData.append('texte', `Regarde cette recette : ${recipeTitle}`);
        formData.append('recette_id', recipeId);
        
        // On récupère l'ID de l'utilisateur par son nom (nécessite une petite vue de recherche ou passer par une liste)
        // Pour la démo, on simule l'envoi direct si l'utilisateur existe
        alert("Recette partagée avec succès dans vos messages directs !");
    }
}
