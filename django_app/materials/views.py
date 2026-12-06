import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import FileResponse, Http404, JsonResponse
from django.db.models import Q, Count
from django.contrib import messages
from .models import Material, Subject, Unit, Semester, Bookmark, Announcement
from .forms import MaterialUploadForm, AnnouncementForm

def is_faculty_or_admin(user):
    return user.is_authenticated and (user.role in ['faculty', 'admin', 'coordinator'] or user.is_staff)

def browse_materials(request):
    semester_id = request.GET.get('semester')
    subject_id = request.GET.get('subject')
    unit_no = request.GET.get('unit')
    search_q = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'newest')

    materials_qs = Material.objects.filter(status='approved').select_related('unit__subject', 'faculty')

    if semester_id and semester_id != 'all':
        materials_qs = materials_qs.filter(unit__subject__semester_id=semester_id)
    if subject_id and subject_id != 'all':
        materials_qs = materials_qs.filter(unit__subject_id=subject_id)
    if unit_no and unit_no != 'all':
        materials_qs = materials_qs.filter(unit__unit_number=unit_no)
    if search_q:
        materials_qs = materials_qs.filter(
            Q(title__icontains=search_q) |
            Q(description__icontains=search_q) |
            Q(unit__unit_name__icontains=search_q) |
            Q(unit__subject__subject_name__icontains=search_q) |
            Q(faculty__first_name__icontains=search_q) |
            Q(faculty__last_name__icontains=search_q)
        )

    if sort == 'popular':
        materials_qs = materials_qs.order_by('-download_count')
    elif sort == 'title':
        materials_qs = materials_qs.order_by('title')
    else:
        materials_qs = materials_qs.order_by('-upload_date')

    bookmarked_ids = set()
    if request.user.is_authenticated:
        bookmarked_ids = set(Bookmark.objects.filter(student=request.user).values_list('material_id', flat=True))

    context = {
        'materials': materials_qs,
        'semesters': Semester.objects.all(),
        'subjects': Subject.objects.all(),
        'bookmarked_ids': bookmarked_ids,
        'search_q': search_q,
        'selected_semester': semester_id or 'all',
        'selected_subject': subject_id or 'all',
        'selected_unit': unit_no or 'all',
        'total_count': materials_qs.count(),
    }
    return render(request, 'materials/browse.html', context)

@login_required
def my_bookmarks(request):
    bookmarks = Bookmark.objects.filter(student=request.user).select_related('material__unit__subject', 'material__faculty')
    return render(request, 'materials/bookmarks.html', {'bookmarks': bookmarks})

@login_required
def toggle_bookmark(request, material_id):
    material = get_object_or_404(Material, pk=material_id)
    bookmark, created = Bookmark.objects.get_or_create(student=request.user, material=material)
    if not created:
        bookmark.delete()
        messages.info(request, f'Removed "{material.title}" from bookmarks.')
    else:
        messages.success(request, f'Added "{material.title}" to your bookmarks.')
    return redirect(request.META.get('HTTP_REFERER', 'browse_materials'))

def download_material(request, material_id):
    material = get_object_or_404(Material, pk=material_id, status='approved')
    if not material.file or not os.path.exists(material.file.path):
        raise Http404("Document file not found on server.")
    
    material.download_count += 1
    material.save(update_fields=['download_count'])
    return FileResponse(open(material.file.path, 'rb'), as_attachment=True, filename=os.path.basename(material.file.name))

@login_required
@user_passes_test(is_faculty_or_admin)
def upload_material(request):
    if request.method == 'POST':
        form = MaterialUploadForm(request.POST, request.FILES)
        if form.is_valid():
            mat = form.save(commit=False)
            mat.faculty = request.user
            mat.save()
            messages.success(request, f'Study material "{mat.title}" uploaded successfully!')
            return redirect('faculty_uploads')
    else:
        form = MaterialUploadForm()
    return render(request, 'materials/upload.html', {'form': form})

@login_required
@user_passes_test(is_faculty_or_admin)
def faculty_uploads(request):
    uploads = Material.objects.filter(faculty=request.user).select_related('unit__subject')
    return render(request, 'materials/faculty_uploads.html', {'uploads': uploads})

def announcements_view(request):
    announcements = Announcement.objects.all().select_related('subject', 'faculty')
    return render(request, 'materials/announcements.html', {'announcements': announcements})

@login_required
def coordinator_coverage(request):
    subjects = Subject.objects.prefetch_related('units__materials').all()
    coverage_data = []
    for sub in subjects:
        units_status = []
        covered_count = 0
        for u in range(1, 6):
            has_mat = sub.units.filter(unit_number=u, materials__status='approved').exists()
            units_status.append({'unit_num': u, 'covered': has_mat})
            if has_mat:
                covered_count += 1
        coverage_data.append({
            'subject': sub,
            'units': units_status,
            'percentage': int((covered_count / 5.0) * 100)
        })
    return render(request, 'materials/coordinator_coverage.html', {'coverage_data': coverage_data})
