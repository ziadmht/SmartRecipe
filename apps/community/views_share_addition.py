# Ajouter cette vue à apps/community/views.py à la fin

@login_required
def share_post_to_user(request, post_id, recipient_id):
    """
    Envoyer un post du FoodGram à un utilisateur via messagerie directe.
    """
    post = get_object_or_404(Post, id=post_id)
    recipient = get_object_or_404(User, id=recipient_id)
    
    # Créer un DirectPost
    DirectPost.objects.create(
        expediteur=request.user,
        destinataire=recipient,
        image=post.image,
        legende=post.legende,
        recette_liee=post.recette_liee
    )
    
    return JsonResponse({'success': True, 'message': f'Post partagé avec {recipient.username}!'})

# Ajouter la route à apps/community/urls.py
# path('share-post/<int:post_id>/<int:recipient_id>/', views.share_post_to_user, name='share_post_to_user'),
