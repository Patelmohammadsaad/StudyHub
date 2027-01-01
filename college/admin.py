from django import forms
from django.contrib import admin
from .models import University, Course, Semester, CollegeSubject, CollegeBook, CollegeNote, CollegePaper


class CollegeSubjectAdminForm(forms.ModelForm):
    university = forms.ModelChoiceField(
        queryset=University.objects.all(),
        required=False,
        label='University',
    )

    class Meta:
        model = CollegeSubject
        fields = ['university', 'course', 'semester', 'name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        uni_id = None
        if self.instance and self.instance.pk and getattr(self.instance, 'course_id', None):
            uni_id = self.instance.course.university_id
        if self.data.get('university'):
            uni_id = self.data.get('university')
        if uni_id:
            self.fields['course'].queryset = Course.objects.filter(university_id=uni_id)
            self.fields['university'].initial = uni_id
        else:
            self.fields['course'].queryset = Course.objects.none()
        self.fields['semester'].queryset = Semester.objects.all()


class ChainedCollegeSubjectForm(forms.ModelForm):
    university = forms.ModelChoiceField(
        queryset=University.objects.all(),
        required=False,
        label='University',
    )
    course = forms.ModelChoiceField(
        queryset=Course.objects.none(),
        required=False,
        label='Course',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        uni_id = None
        course_id = None
        if self.instance and self.instance.pk and getattr(self.instance, 'subject_id', None):
            uni_id = self.instance.subject.course.university_id
            course_id = self.instance.subject.course_id
        if self.data.get('university'):
            uni_id = self.data.get('university')
        if self.data.get('course'):
            course_id = self.data.get('course')
        if uni_id:
            self.fields['course'].queryset = Course.objects.filter(university_id=uni_id)
            self.fields['university'].initial = uni_id
        else:
            self.fields['course'].queryset = Course.objects.none()
        if course_id:
            self.fields['subject'].queryset = CollegeSubject.objects.filter(course_id=course_id)
            self.fields['course'].initial = course_id
        else:
            self.fields['subject'].queryset = CollegeSubject.objects.none()


class CollegeBookAdminForm(ChainedCollegeSubjectForm):
    class Meta:
        model = CollegeBook
        fields = ['university', 'course', 'subject', 'title', 'pdf']


class CollegeNoteAdminForm(ChainedCollegeSubjectForm):
    class Meta:
        model = CollegeNote
        fields = ['university', 'course', 'subject', 'title', 'note_type', 'pdf']


class CollegePaperAdminForm(ChainedCollegeSubjectForm):
    class Meta:
        model = CollegePaper
        fields = ['university', 'course', 'subject', 'title', 'year', 'pdf', 'solution_pdf']


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['name', 'university']
    list_filter = ['university']


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ['number', 'course']
    list_filter = ['course__university', 'course']


class ChainedCollegeAdmin(admin.ModelAdmin):
    class Media:
        js = ['admin_filter.js']


@admin.register(CollegeSubject)
class CollegeSubjectAdmin(ChainedCollegeAdmin):
    form = CollegeSubjectAdminForm
    list_display = ['name', 'semester', 'course']
    list_filter = ['course__university', 'course', 'semester']


@admin.register(CollegeBook)
class CollegeBookAdmin(ChainedCollegeAdmin):
    form = CollegeBookAdminForm
    list_display = ['title', 'subject']
    list_filter = ['subject__course__university', 'subject__course', 'subject']


@admin.register(CollegeNote)
class CollegeNoteAdmin(ChainedCollegeAdmin):
    form = CollegeNoteAdminForm
    list_display = ['title', 'note_type', 'subject']
    list_filter = ['note_type', 'subject__course__university', 'subject__course', 'subject']


@admin.register(CollegePaper)
class CollegePaperAdmin(ChainedCollegeAdmin):
    form = CollegePaperAdminForm
    list_display = ['title', 'subject', 'year']
    list_filter = ['subject__course__university', 'subject__course', 'subject', 'year']