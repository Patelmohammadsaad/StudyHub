from django.shortcuts import render, get_object_or_404, redirect
from django.http import FileResponse, Http404, JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import SchoolClass, Subject, Book, Note, Paper
from .serializers import SchoolClassSerializer, SubjectSerializer, BookSerializer, NoteSerializer, PaperSerializer, Banner, BannerSerializer
from django.db.models import Q, Exists, OuterRef
from college.models import University, Course, CollegeSubject, CollegeBook, CollegeNote, CollegePaper


# Home View
def home(request):
    classes = SchoolClass.objects.all().order_by('number')
    from college.models import University
    universities = University.objects.all()
    return render(request, 'core/home.html', {'classes': classes, 'universities': universities})

# School Page View
def school_page(request):
    classes = SchoolClass.objects.all().order_by('number')
    return render(request, 'core/school.html', {'classes': classes})


# Class Detail View - Show Subjects of one Class
def class_detail(request, pk):
    school_class = get_object_or_404(SchoolClass, pk=pk)
    subjects = Subject.objects.filter(school_class=school_class)
    return render(request, 'core/class_detail.html', {'school_class': school_class, 'subjects': subjects})


# PDF View - Book, Note, Paper, Solution sab browser me khulenge
def pdf_view(request, kind, pk):
    if kind == 'book':
        obj = get_object_or_404(Book, pk=pk)
        file = obj.pdf
    elif kind == 'note':
        obj = get_object_or_404(Note, pk=pk)
        file = obj.pdf
    elif kind == 'paper':
        obj = get_object_or_404(Paper, pk=pk)
        file = obj.pdf
    elif kind == 'solution':
        obj = get_object_or_404(Paper, pk=pk)
        file = obj.solution_pdf
    else:
        raise Http404("PDF not found")
    return FileResponse(file.open('rb'), content_type='application/pdf')


# Subject Books View - Direct Book PDF open
def subject_books(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    book = Book.objects.filter(subject=subject).first()
    if book:
        return redirect('pdf_view', kind='book', pk=book.pk)
    return render(request, 'core/subject_books.html', {'subject': subject, 'books': []})


# Subject Notes View - Show Notes list of one Subject
def subject_notes(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    notes = Note.objects.filter(subject=subject)
    return render(request, 'core/subject_notes.html', {'subject': subject, 'notes': notes})

# Subject Papers View - Show Papers of one Subject
def subject_papers(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    papers = Paper.objects.filter(subject=subject).order_by('-year')
    return render(request, 'core/subject_papers.html', {'subject': subject, 'papers': papers})


# //////////////////////////////////////////////////////////////////////////////
# API Views - App ke liye, alag rakha hai


@api_view(['GET'])
def api_classes(request):
    classes = SchoolClass.objects.all().order_by('number')
    serializer = SchoolClassSerializer(classes, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_subjects(request, pk):
    subjects = Subject.objects.filter(school_class_id=pk)
    serializer = SubjectSerializer(subjects, many=True)
    return Response(serializer.data)


# Combined API - ek call me subjects + has_book/has_note/has_paper flags
# App me 21 calls ki jagah 1 call hogi, isliye subject page fast khulega
@api_view(['GET'])
def api_subjects_with_flags(request, pk):
    subjects = Subject.objects.filter(school_class_id=pk).annotate(
        has_book=Exists(Book.objects.filter(subject_id=OuterRef('pk'))),
        has_note=Exists(Note.objects.filter(subject_id=OuterRef('pk'))),
        has_paper=Exists(Paper.objects.filter(subject_id=OuterRef('pk'))),
    )
    data = [
        {
            'id': s.id,
            'name': s.name,
            'has_book': s.has_book,
            'has_note': s.has_note,
            'has_paper': s.has_paper,
        }
        for s in subjects
    ]
    return Response(data)


@api_view(['GET'])
def api_papers(request, pk):
    papers = Paper.objects.filter(subject_id=pk).order_by('-year')
    serializer = PaperSerializer(papers, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def api_books(request, pk):
    books = Book.objects.filter(subject_id=pk)
    serializer = BookSerializer(books, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_notes(request, pk):
    notes = Note.objects.filter(subject_id=pk)
    serializer = NoteSerializer(notes, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def api_banners(request):
    banners = Banner.objects.filter(is_active=True)
    serializer = BannerSerializer(banners, many=True)
    return Response(serializer.data)

ENGLISH_TO_GUJARATI = {
    'math': 'ગણિત',
    'maths': 'ગણિત',
    'mathematics': 'ગણિત',
    'english': 'અંગ્રેજી',
    'gujarati': 'ગુજરાતી',
    'hindi': 'હિન્દી',
    'science': 'વિજ્ઞાન',
    'science and technology': 'વિજ્ઞાન અને ટેકનોલોજી',
    'social science': 'સામાજિક વિજ્ઞાન',
    'social': 'સામાજિક વિજ્ઞાન',
    'sanskrit': 'સંસ્કૃત',
}


def _search_terms(q):
    terms = [q]
    ql = q.lower()
    for key, val in ENGLISH_TO_GUJARATI.items():
        if ql in key or key.startswith(ql):
            if val not in terms:
                terms.append(val)
    return terms


def _name_q(terms):
    query = Q()
    for t in terms:
        query |= Q(name__icontains=t)
    return query


def _title_q(terms):
    query = Q()
    for t in terms:
        query |= Q(title__icontains=t) | Q(subject__name__icontains=t)
    return query


@api_view(['GET'])
def api_search(request):
    q = request.GET.get('q', '').strip()
    empty = {'classes': [], 'subjects': [], 'books': [], 'notes': [], 'papers': [], 'universities': [], 'courses': [], 'college_subjects': [], 'college_books': [], 'college_notes': [], 'college_papers': []}
    if not q:
        return Response(empty)

    terms = _search_terms(q)
    classes = SchoolClass.objects.filter(_name_q(terms))
    subjects = Subject.objects.filter(_name_q(terms)).select_related('school_class')
    books = Book.objects.filter(_title_q(terms)).select_related('subject')
    notes = Note.objects.filter(_title_q(terms)).select_related('subject')
    papers = Paper.objects.filter(_title_q(terms)).select_related('subject')
    universities = University.objects.filter(_name_q(terms))
    courses = Course.objects.filter(_name_q(terms)).select_related('university')
    college_subjects = CollegeSubject.objects.filter(_name_q(terms)).select_related('course')
    college_books = CollegeBook.objects.filter(_title_q(terms)).select_related('subject')
    college_notes = CollegeNote.objects.filter(_title_q(terms)).select_related('subject')
    college_papers = CollegePaper.objects.filter(_title_q(terms)).select_related('subject')

    data = {
        'classes': [{'id': c.id, 'number': c.number, 'name': c.name} for c in classes],
        'subjects': [{'id': s.id, 'name': s.name, 'school_class': s.school_class_id, 'class_name': s.school_class.name} for s in subjects],
        'books': [{'id': b.id, 'title': b.title, 'pdf': b.pdf.url if b.pdf else '', 'subject_name': b.subject.name} for b in books],
        'notes': [{'id': n.id, 'title': n.title, 'pdf': n.pdf.url if n.pdf else '', 'subject_name': n.subject.name} for n in notes],
        'papers': [{'id': p.id, 'title': p.title, 'year': p.year, 'pdf': p.pdf.url if p.pdf else '', 'solution_pdf': p.solution_pdf.url if p.solution_pdf else '', 'subject_name': p.subject.name} for p in papers],
        'universities': [{'id': u.id, 'name': u.name} for u in universities],
        'courses': [{'id': c.id, 'name': c.name, 'university': c.university_id, 'university_name': c.university.name} for c in courses],
        'college_subjects': [{'id': s.id, 'name': s.name, 'course': s.course_id, 'course_name': s.course.name} for s in college_subjects],
        'college_books': [{'id': b.id, 'title': b.title, 'pdf': b.pdf.url if b.pdf else '', 'subject_name': b.subject.name} for b in college_books],
        'college_notes': [{'id': n.id, 'title': n.title, 'pdf': n.pdf.url if n.pdf else '', 'subject_name': n.subject.name} for n in college_notes],
        'college_papers': [{'id': p.id, 'title': p.title, 'year': p.year, 'pdf': p.pdf.url if p.pdf else '', 'solution_pdf': p.solution_pdf.url if p.solution_pdf else '', 'subject_name': p.subject.name} for p in college_papers],
    }
    return Response(data)


# //////////////////////////////////////////////////////////////////////////////
# Admin AJAX - Admin form me Class select karne par uske Subjects dene ke liye

@staff_member_required
def subjects_by_class(request):
    class_id = request.GET.get('class_id')
    if not class_id:
        return JsonResponse([], safe=False)
    subjects = Subject.objects.filter(school_class_id=class_id).values('id', 'name')
    return JsonResponse(list(subjects), safe=False)