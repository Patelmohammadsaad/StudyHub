from django.shortcuts import render, get_object_or_404, redirect
from django.http import FileResponse, Http404, JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Exists, OuterRef
from .models import University, Course, Semester, CollegeSubject, CollegeBook, CollegePaper, CollegeNote
from .serializers import UniversitySerializer, CourseSerializer, SemesterSerializer, CollegeSubjectSerializer, CollegeBookSerializer, CollegeNoteSerializer, CollegePaperSerializer

# College Home View - Show Universities
def college_home(request):
    universities = University.objects.all()
    return render(request, 'college/college_home.html', {'universities': universities})


# University Detail View - Show Courses of one University
def university_detail(request, pk):
    university = get_object_or_404(University, pk=pk)
    courses = Course.objects.filter(university=university)
    return render(request, 'college/university_detail.html', {'university': university, 'courses': courses})


# Course Detail View - Show Semesters of one Course
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    semesters = Semester.objects.filter(course=course).order_by('number')
    return render(request, 'college/course_detail.html', {'course': course, 'semesters': semesters})


# Semester Detail View - Show Subjects of one Semester
def semester_detail(request, pk):
    semester = get_object_or_404(Semester, pk=pk)
    subjects = CollegeSubject.objects.filter(semester=semester)
    return render(request, 'college/semester_detail.html', {'semester': semester, 'course': semester.course, 'subjects': subjects})


# College PDF View - Book, Note, Paper, Solution sab browser me khulenge
def pdf_view(request, kind, pk):
    if kind == 'book':
        obj = get_object_or_404(CollegeBook, pk=pk)
        file = obj.pdf
    elif kind == 'note':
        obj = get_object_or_404(CollegeNote, pk=pk)
        file = obj.pdf
    elif kind == 'paper':
        obj = get_object_or_404(CollegePaper, pk=pk)
        file = obj.pdf
    elif kind == 'solution':
        obj = get_object_or_404(CollegePaper, pk=pk)
        file = obj.solution_pdf
    else:
        raise Http404("PDF not found")
    return FileResponse(file.open('rb'), content_type='application/pdf')


# College Subject Syllabus View - Direct Syllabus PDF open
def course_syllabus(request, pk):
    subject = get_object_or_404(CollegeSubject, pk=pk)
    syllabus = CollegeNote.objects.filter(subject=subject, note_type='syllabus').first()
    if syllabus:
        return redirect('college_pdf_view', kind='note', pk=syllabus.pk)
    return render(request, 'college/course_notes.html', {'subject': subject, 'notes': []})


# College Subject Books View - Direct Book PDF open
def course_books(request, pk):
    subject = get_object_or_404(CollegeSubject, pk=pk)
    book = CollegeBook.objects.filter(subject=subject).first()
    if book:
        return redirect('college_pdf_view', kind='book', pk=book.pk)
    return render(request, 'college/course_books.html', {'subject': subject, 'books': []})


# College Subject Papers View - Show Old Papers of one Subject
def course_papers(request, pk):
    subject = get_object_or_404(CollegeSubject, pk=pk)
    papers = CollegePaper.objects.filter(subject=subject).order_by('-year')
    return render(request, 'college/course_papers.html', {'subject': subject, 'papers': papers})

# College Subject Notes View - Show Notes list of one Subject (Syllabus alag hai)
def course_notes(request, pk):
    subject = get_object_or_404(CollegeSubject, pk=pk)
    notes = CollegeNote.objects.filter(subject=subject, note_type='note')
    return render(request, 'college/course_notes.html', {'subject': subject, 'notes': notes})


# //////////////////////////////////////////////////////////////////////////////
# API Views - App ke liye, alag rakha hai


@api_view(['GET'])
def api_universities(request):
    universities = University.objects.all()
    serializer = UniversitySerializer(universities, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_courses(request, pk):
    courses = Course.objects.filter(university_id=pk)
    serializer = CourseSerializer(courses, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def api_semesters(request, pk):
    semesters = Semester.objects.filter(course_id=pk).order_by('number')
    serializer = SemesterSerializer(semesters, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_semester_subjects_with_flags(request, pk):
    subjects = CollegeSubject.objects.filter(semester_id=pk).annotate(
        has_syllabus=Exists(CollegeNote.objects.filter(subject_id=OuterRef('pk'), note_type='syllabus')),
        has_book=Exists(CollegeBook.objects.filter(subject_id=OuterRef('pk'))),
        has_note=Exists(CollegeNote.objects.filter(subject_id=OuterRef('pk'), note_type='note')),
        has_paper=Exists(CollegePaper.objects.filter(subject_id=OuterRef('pk'))),
    )
    data = [
        {
            'id': s.id,
            'name': s.name,
            'has_syllabus': s.has_syllabus,
            'has_book': s.has_book,
            'has_note': s.has_note,
            'has_paper': s.has_paper,
        }
        for s in subjects
    ]
    return Response(data)


@api_view(['GET'])
def api_college_subjects(request, pk):
    subjects = CollegeSubject.objects.filter(course_id=pk)
    serializer = CollegeSubjectSerializer(subjects, many=True)
    return Response(serializer.data)


# Combined API - ek call me subjects + has_syllabus/has_book/has_note/has_paper flags
# App me 3 calls per subject ki jagah 1 call hogi, isliye subject page fast khulega
@api_view(['GET'])
def api_college_subjects_with_flags(request, pk):
    subjects = CollegeSubject.objects.filter(course_id=pk).annotate(
        has_syllabus=Exists(CollegeNote.objects.filter(subject_id=OuterRef('pk'), note_type='syllabus')),
        has_book=Exists(CollegeBook.objects.filter(subject_id=OuterRef('pk'))),
        has_note=Exists(CollegeNote.objects.filter(subject_id=OuterRef('pk'), note_type='note')),
        has_paper=Exists(CollegePaper.objects.filter(subject_id=OuterRef('pk'))),
    )
    data = [
        {
            'id': s.id,
            'name': s.name,
            'has_syllabus': s.has_syllabus,
            'has_book': s.has_book,
            'has_note': s.has_note,
            'has_paper': s.has_paper,
        }
        for s in subjects
    ]
    return Response(data)


@api_view(['GET'])
def api_college_syllabus(request, pk):
    syllabus = CollegeNote.objects.filter(subject_id=pk, note_type='syllabus')
    serializer = CollegeNoteSerializer(syllabus, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_college_books(request, pk):
    books = CollegeBook.objects.filter(subject_id=pk)
    serializer = CollegeBookSerializer(books, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_college_notes(request, pk):
    notes = CollegeNote.objects.filter(subject_id=pk, note_type='note')
    serializer = CollegeNoteSerializer(notes, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_college_papers(request, pk):
    papers = CollegePaper.objects.filter(subject_id=pk).order_by('-year')
    serializer = CollegePaperSerializer(papers, many=True)
    return Response(serializer.data)


# //////////////////////////////////////////////////////////////////////////////
# Admin AJAX - Admin form me University/Course select karne par related list dene ke liye

@staff_member_required
def courses_by_university(request):
    university_id = request.GET.get('university_id')
    if not university_id:
        return JsonResponse([], safe=False)
    courses = Course.objects.filter(university_id=university_id).values('id', 'name')
    return JsonResponse(list(courses), safe=False)


@staff_member_required
def subjects_by_course(request):
    course_id = request.GET.get('course_id')
    if not course_id:
        return JsonResponse([], safe=False)
    subjects = CollegeSubject.objects.filter(course_id=course_id).values('id', 'name')
    return JsonResponse(list(subjects), safe=False)