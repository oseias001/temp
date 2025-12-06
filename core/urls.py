# filepath: c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\06 - Colletor\BlackList\core\urls.py
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .forms import CustomAuthenticationForm

urlpatterns = [
    # Rotas de páginas principais e autenticação
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(
        template_name='core/login.html',
        authentication_form=CustomAuthenticationForm
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(
        template_name='core/logout.html',
        next_page='home'
    ), name='logout'),

    # Rotas para denúncias (Reports)
    path('add-report/', views.add_report, name='add_report'),
    path('report/<int:pk>/', views.report_detail, name='report_detail'),
    
    # Validação e Moderação
    path('scammer/<int:pk>/validate/', views.validate_scammer, name='validate_scammer'),
    path('scammer/<int:pk>/approve/', views.approve_scammer, name='approve_scammer'),
    path('scammer/<int:pk>/delete/', views.delete_scammer, name='delete_scammer'),
    path('scammer/<int:pk>/edit/', views.edit_scammer, name='edit_scammer'),
    path('report/<int:pk>/delete/', views.delete_report, name='delete_report'),
    path('moderation/', views.moderation_dashboard, name='moderation_dashboard'),
]