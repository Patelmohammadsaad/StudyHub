from django.urls import path
from . import views

urlpatterns = [
    path('', views.college_home, name='college_home'),
    path('university/<int:pk>/', views.university_detail, name='university_detail'),
    path('course/<int:pk>/', views.course_detail, name='course_detail'),
    path('semester/<int:pk>/', views.semester_detail, name='semester_detail'),
    path('subject/<int:pk>/syllabus/', views.course_syllabus, name='course_syllabus'),
    path('subject/<int:pk>/notes/', views.course_notes, name='course_notes'),
    path('subject/<int:pk>/papers/', views.course_papers, name='course_papers'),
    path('subject/<int:pk>/books/', views.course_books, name='course_books'),
    path('pdf/<str:kind>/<int:pk>/', views.pdf_view, name='college_pdf_view'),

    # //////////////////////////////////////////////////////////////////////////////
    path('api/universities/', views.api_universities, name='api_universities'),
    path('api/universities/<int:pk>/courses/', views.api_courses, name='api_courses'),
    path('api/courses/<int:pk>/subjects/', views.api_college_subjects, name='api_college_subjects'),
    path('api/courses/<int:pk>/subjects-with-flags/', views.api_college_subjects_with_flags, name='api_college_subjects_with_flags'),
    path('api/subjects/<int:pk>/syllabus/', views.api_college_syllabus, name='api_college_syllabus'),
    path('api/subjects/<int:pk>/books/', views.api_college_books, name='api_college_books'),
    path('api/subjects/<int:pk>/notes/', views.api_college_notes, name='api_college_notes'),
    path('api/subjects/<int:pk>/papers/', views.api_college_papers, name='api_college_papers'),
    path('api/courses/<int:pk>/semesters/', views.api_semesters, name='api_semesters'),
    path('api/semesters/<int:pk>/subjects-with-flags/', views.api_semester_subjects_with_flags, name='api_semester_subjects_with_flags'),

    # //////////////////////////////////////////////////////////////////////////////
    path('ajax/courses/', views.courses_by_university, name='ajax_courses'),
    path('ajax/subjects/', views.subjects_by_course, name='ajax_college_subjects'),
]