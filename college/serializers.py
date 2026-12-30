from rest_framework import serializers
from .models import University, Course, Semester, CollegeSubject, CollegeBook, CollegeNote, CollegePaper


class UniversitySerializer(serializers.ModelSerializer):
    class Meta:
        model = University
        fields = ['id', 'name']


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['id', 'university', 'name']


class SemesterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Semester
        fields = ['id', 'course', 'number']


class CollegeSubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = CollegeSubject
        fields = ['id', 'course', 'semester', 'name']


class CollegeBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = CollegeBook
        fields = ['id', 'subject', 'title', 'pdf']


class CollegeNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CollegeNote
        fields = ['id', 'subject', 'title', 'pdf']


class CollegePaperSerializer(serializers.ModelSerializer):
    class Meta:
        model = CollegePaper
        fields = ['id', 'subject', 'title', 'year', 'pdf', 'solution_pdf']