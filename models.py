from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator

class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('faculty', 'Faculty Member'),
        ('coordinator', 'Subject Coordinator'),
        ('admin', 'Administrator'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

class Semester(models.Model):
    semester_name = models.CharField(max_length=50, unique=True)
    academic_year = models.CharField(max_length=20, default='2026-2027')

    class Meta:
        ordering = ['semester_name']

    def __str__(self):
        return self.semester_name

class Subject(models.Model):
    subject_code = models.CharField(max_length=20, unique=True)
    subject_name = models.CharField(max_length=150)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='subjects')
    department = models.CharField(max_length=100, default='Computer Science & Engineering')

    class Meta:
        ordering = ['subject_code']

    def __str__(self):
        return f"{self.subject_code} - {self.subject_name}"

class Unit(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='units')
    unit_number = models.PositiveIntegerField()
    unit_name = models.CharField(max_length=150)

    class Meta:
        unique_together = ('subject', 'unit_number')
        ordering = ['subject', 'unit_number']

    def __str__(self):
        return f"{self.subject.subject_code} - Unit {self.unit_number}: {self.unit_name}"

def material_upload_path(instance, filename):
    return f"materials/{instance.unit.subject.subject_code}/unit_{instance.unit.unit_number}/{filename}"

class Material(models.Model):
    TYPE_CHOICES = (
        ('PDF', 'Lecture Notes (PDF)'),
        ('PPT', 'Presentation (PPT/PPTX)'),
        ('DOC', 'Document / Assignment (DOC/DOCX)'),
        ('QP', 'Previous Year Question Paper (QP)'),
    )
    STATUS_CHOICES = (
        ('approved', 'Approved'),
        ('pending', 'Pending Approval'),
        ('rejected', 'Rejected'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='materials')
    faculty = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'faculty'})
    file = models.FileField(
        upload_to=material_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'ppt', 'pptx', 'doc', 'docx'])]
    )
    file_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='PDF')
    upload_date = models.DateTimeField(auto_now_add=True)
    download_count = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='approved')

    class Meta:
        ordering = ['-upload_date']

    def save(self, *args, **kwargs):
        if self.file and not self.file_type:
            ext = self.file.name.split('.')[-1].upper()
            if 'PPT' in ext:
                self.file_type = 'PPT'
            elif 'DOC' in ext:
                self.file_type = 'DOC'
            else:
                self.file_type = 'PDF'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.unit.subject.subject_code})"

class Bookmark(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'student'}, related_name='bookmarks')
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='bookmarked_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'material')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.username} -> {self.material.title}"

class Announcement(models.Model):
    PRIORITY_CHOICES = (
        ('Normal', 'General Information'),
        ('Important', 'Important Announcement'),
        ('Exam', 'Exam / Mid-Term Alert'),
    )
    faculty = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'faculty'})
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=200)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='Normal')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.priority}] {self.title} - {self.subject.subject_code}"
