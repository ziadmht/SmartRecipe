# Ajout des imports en haut de community/views.py
# from .models import DirectPost
# from .forms import DirectPostForm

# Ajouter ces vues à la fin de community/views.py

@login_required
def direct_post_create(request, recipient_id):
    """
    Permet aux utilisateurs d'envoyer un post direct à un contact (comme Instagram DM).
    """
    recipient = get_object_or_404(User, id=recipient_id)
    
    # Vérifier que le destinataire est un ami ou qu'une conversation existe
    my_following = request.user.following.all()
    my_followers = request.user.followers.all()
    is_friend = recipient in my_following or recipient in my_followers
    
    has_conversation = Message.objects.filter(
        (Q(expediteur=request.user) & Q(destinataire=recipient)) |
        (Q(expediteur=recipient) & Q(destinataire=request.user))
    ).exists()
    
    if not is_friend and not has_conversation:
        messages.error(request, "Vous devez être amis pour envoyer un post direct.")
        return redirect('accounts:messages')
    
    if request.method == 'POST':
        form = DirectPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.expediteur = request.user
            post.destinataire = recipient
            post.save()
            messages.success(request, f"Post envoyé à {recipient.username}!")
            return redirect('accounts:messages')
    else:
        form = DirectPostForm()
        form.fields['recette_liee'].queryset = Recette.objects.filter(auteur=request.user)
    
    return render(request, 'community/direct_post_form.html', {
        'form': form,
        'recipient': recipient
    })

@login_required
def direct_posts_list(request, user_id):
    """
    Affiche les posts directs reçus d'un utilisateur.
    """
    other_user = get_object_or_404(User, id=user_id)
    
    # Récupérer les posts directs (envoyés et reçus)
    direct_posts = DirectPost.objects.filter(
        (Q(expediteur=request.user) & Q(destinataire=other_user)) |
        (Q(expediteur=other_user) & Q(destinataire=request.user))
    ).order_by('-date_envoi')
    
    # Marquer comme vu
    DirectPost.objects.filter(expediteur=other_user, destinataire=request.user).update(vu=True)
    
    return render(request, 'community/direct_posts.html', {
        'posts': direct_posts,
        'other_user': other_user
    })
