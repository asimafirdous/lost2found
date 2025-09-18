from django.urls import path
from . import views
from .views import CustomLoginView
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('post/', views.post_item, name='post_item'),
    path('item/<int:pk>/', views.item_detail, name='item_detail'),
    path('item/<int:pk>/found/', views.mark_found, name='mark_found'),
    path('profile/', views.profile, name='profile'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notification/<int:nid>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('', include('core.urls')),

]
