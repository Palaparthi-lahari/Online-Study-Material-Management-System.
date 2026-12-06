from django.urls import path
from . import views

urlpatterns = [
    path('', views.browse_materials, name='browse_materials'),
    path('bookmarks/', views.my_bookmarks, name='my_bookmarks'),
    path('bookmarks/toggle/<int:material_id>/', views.toggle_bookmark, name='toggle_bookmark'),
    path('download/<int:material_id>/', views.download_material, name='download_material'),
    path('upload/', views.upload_material, name='upload_material'),
    path('my-uploads/', views.faculty_uploads, name='faculty_uploads'),
    path('announcements/', views.announcements_view, name='announcements'),
    path('syllabus-coverage/', views.coordinator_coverage, name='coordinator_coverage'),
]
