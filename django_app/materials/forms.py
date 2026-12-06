from django import forms
from .models import Material, Announcement, Unit, Subject, Semester

class MaterialUploadForm(forms.ModelForm):
    semester = forms.ModelChoiceField(
        queryset=Semester.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_semester'})
    )
    
    class Meta:
        model = Material
        fields = ['title', 'unit', 'file_type', 'file', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Unit 2: Use Case Modeling'}),
            'unit': forms.Select(attrs={'class': 'form-select'}),
            'file_type': forms.Select(attrs={'class': 'form-select'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Topics covered in this document...'}),
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Check maximum size 25MB
            if file.size > 25 * 1024 * 1024:
                raise forms.ValidationError("File size exceeds the maximum permitted limit of 25 MB.")
        return file

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['subject', 'title', 'priority', 'message']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Announcement title'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write announcement details...'}),
        }
