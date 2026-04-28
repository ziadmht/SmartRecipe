from django.urls import path
from . import views

app_name = 'community'

urlpatterns = [
    path('fil-actualite/', views.feed, name='feed'),
    path('publier-moment/', views.post_create, name='post_create'),
    path('actualites/', views.news_feed, name='news_feed'),
    path('mes-favoris/', views.favorites, name='favorites'),
    path('toggle-like/<int:recipe_id>/', views.toggle_like, name='toggle_like'),
    path('toggle-like-post/<int:post_id>/', views.toggle_like_post, name='toggle_like_post'),
    path('toggle-favorite/<int:recipe_id>/', views.toggle_favorite, name='toggle_favorite'),
    path('toggle-favorite-news/<int:article_id>/', views.toggle_favorite_news, name='toggle_favorite_news'),
    path('add-comment/<int:post_id>/', views.add_comment, name='add_comment'),
    path('admin/news/', views.admin_news_list, name='admin_news_list'),
    path('admin/news/delete/<int:article_id>/', views.admin_delete_article, name='admin_delete_article'),
    path('direct-post/create/<int:recipient_id>/', views.direct_post_create, name='direct_post_create'),
    path('direct-posts/<int:user_id>/', views.direct_posts_list, name='direct_posts'),
    path('share-post/<int:post_id>/<int:recipient_id>/', views.share_post_to_user, name='share_post_to_user'),
    path('repost/<int:post_id>/', views.repost_post, name='repost_post'),
    path('get-follows/', views.get_follows, name='get_follows'),
]
