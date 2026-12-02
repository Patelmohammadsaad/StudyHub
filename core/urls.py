from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('class/<int:pk>/', views.class_detail, name='class_detail'),
    path('school/', views.school_page, name='school_page'),
    path('subject/<int:pk>/papers/', views.subject_papers, name='subject_papers'),
    path('subject/<int:pk>/books/', views.subject_books, name='subject_books'),
    path('subject/<int:pk>/notes/', views.subject_notes, name='subject_notes'),
    path('pdf/<str:kind>/<int:pk>/', views.pdf_view, name='pdf_view'),

    # //////////////////////////////////////////////////////////////////////////////
    path('api/classes/', views.api_classes, name='api_classes'),
    path('api/classes/<int:pk>/subjects/', views.api_subjects, name='api_subjects'),
    path('api/classes/<int:pk>/subjects-with-flags/', views.api_subjects_with_flags, name='api_subjects_with_flags'),
    path('api/subjects/<int:pk>/papers/', views.api_papers, name='api_papers'),
    path('api/subjects/<int:pk>/books/', views.api_books, name='api_books'),
    path('api/subjects/<int:pk>/notes/', views.api_notes, name='api_notes'),
    path('api/banners/', views.api_banners, name='api_banners'),
    path('api/search/', views.api_search, name='api_search'),

    # ///////////////////////////////////////////////////////////// /////////////////
    path('ajax/subjects/', views.subjects_by_class, name='ajax_subjects'),
]