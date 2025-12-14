from django.urls import path
from . import views
from pages.views_sec import dashboard
from pages.views_cbv import PostListView, PostDetailView

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('hello/<str:name>/', views.hello, name='hello'),
    path('gallery/', views.forum_list, name='forum_list'),
    path('gallery/create/', views.create_forum, name='create_forum'),
    path('gallery/<int:pk>/', views.forum_detail, name='forum_detail'),
    path('gallery/<int:pk>/delete/', views.delete_forum, name='delete_forum'),
    path('gallery/<int:forum_pk>/upload/', views.upload_image, name='upload_image'),
    # path('posts/', views.post_list, name='post_list'),
    path('posts/', PostListView.as_view(), name='post_list'),
    path('posts/new/', views.post_create, name='post_create'),
    # path('posts/<int:pk>/view/', views.post_view, name='post_view'),
    path('posts/<int:pk>/view/', PostDetailView.as_view(), name='post_view'),
    path('posts/<int:pk>/edit/', views.post_update, name='post_update'),
    path('posts/<int:pk>/like/', views.post_like, name='post_like'),
    path('posts/<int:pk>/delete/', views.post_delete, name='post_delete'),
    path('dashboard/', dashboard, name='dashboard'),
]

# pages->templates->pages->html files