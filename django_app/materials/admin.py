from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Semester, Subject, Unit, Material, Bookmark, Announcement

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Academic Role', {'fields': ('role',)}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')

@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('semester_name', 'academic_year')

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('subject_code', 'subject_name', 'semester', 'department')
    list_filter = ('semester', 'department')
    search_fields = ('subject_code', 'subject_name')

@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ('subject', 'unit_number', 'unit_name')
    list_filter = ('subject__semester', 'subject')

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'unit', 'faculty', 'file_type', 'upload_date', 'download_count', 'status')
    list_filter = ('status', 'file_type', 'unit__subject__semester', 'unit__subject')
    search_fields = ('title', 'description', 'faculty__username')
    actions = ['approve_materials', 'reject_materials']

    def approve_materials(self, request, queryset):
        queryset.update(status='approved')
    approve_materials.short_description = "Approve selected materials"

    def reject_materials(self, request, queryset):
        queryset.update(status='rejected')
    reject_materials.short_description = "Reject selected materials"

@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'material', 'created_at')

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'faculty', 'priority', 'created_at')
    list_filter = ('priority', 'subject')
