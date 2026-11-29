from django import forms
from django.contrib import admin
from .models import SchoolClass, Subject, Book, Note, Paper, Banner


class ChainedSubjectForm(forms.ModelForm):
    school_class = forms.ModelChoiceField(
        queryset=SchoolClass.objects.all(),
        required=False,
        label='Class',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        class_id = None
        if self.instance and self.instance.pk and getattr(self.instance, 'subject_id', None):
            class_id = self.instance.subject.school_class_id
        if self.data.get('school_class'):
            class_id = self.data.get('school_class')
        if class_id:
            self.fields['subject'].queryset = Subject.objects.filter(school_class_id=class_id)
            self.fields['school_class'].initial = class_id
        else:
            self.fields['subject'].queryset = Subject.objects.none()


class BookAdminForm(ChainedSubjectForm):
    class Meta:
        model = Book
        fields = ['school_class', 'subject', 'title', 'pdf']


class NoteAdminForm(ChainedSubjectForm):
    class Meta:
        model = Note
        fields = ['school_class', 'subject', 'title', 'pdf']


class PaperAdminForm(ChainedSubjectForm):
    class Meta:
        model = Paper
        fields = ['school_class', 'subject', 'title', 'year', 'pdf', 'solution_pdf']


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ['number', 'name']


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'school_class']
    list_filter = ['school_class']


class ChainedSubjectAdmin(admin.ModelAdmin):
    class Media:
        js = ['admin_filter.js']

    list_filter = ['subject__school_class', 'subject']


@admin.register(Book)
class BookAdmin(ChainedSubjectAdmin):
    form = BookAdminForm
    list_display = ['title', 'subject']


@admin.register(Note)
class NoteAdmin(ChainedSubjectAdmin):
    form = NoteAdminForm
    list_display = ['title', 'subject']


@admin.register(Paper)
class PaperAdmin(ChainedSubjectAdmin):
    form = PaperAdminForm
    list_display = ['title', 'subject', 'year']
    list_filter = ['subject__school_class', 'subject', 'year']




admin.site.register(Banner)