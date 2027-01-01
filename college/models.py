from django.db import models

# University Model - GTU, HNGU
class University(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


# Course Model - Course of one University, like BE IT
class Course(models.Model):
    university = models.ForeignKey(University, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} ({self.university.name})"

    class Meta:
        unique_together = ['university', 'name']


# Semester Model - Semester of one Course, like Sem 1, Sem 2
class Semester(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    number = models.IntegerField()

    def __str__(self):
        return f"Sem {self.number} - {self.course.name}"

    class Meta:
        unique_together = ['course', 'number']
        ordering = ['number']


# College Subject Model - Subject of one Semester, like Maths
class CollegeSubject(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        if self.semester:
            return f"{self.name} - Sem {self.semester.number} - {self.course.name}"
        return f"{self.name} - {self.course.name}"

    def has_syllabus(self):
        return self.collegenote_set.filter(note_type='syllabus').exists()

    def has_note(self):
        return self.collegenote_set.filter(note_type='note').exists()

    class Meta:
        unique_together = ['semester', 'name']



# College Book Model - Book PDF of one College Subject
class CollegeBook(models.Model):
    subject = models.ForeignKey(CollegeSubject, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    pdf = models.FileField(upload_to='pdfs/')

    def __str__(self):
        return self.title

    class Meta:
        unique_together = ['subject', 'title']


# College Note Model - Note / Syllabus PDF of one College Subject
class CollegeNote(models.Model):
    NOTE = 'note'
    SYLLABUS = 'syllabus'
    TYPE_CHOICES = [
        (NOTE, 'Note'),
        (SYLLABUS, 'Syllabus'),
    ]

    subject = models.ForeignKey(CollegeSubject, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    pdf = models.FileField(upload_to='pdfs/')
    note_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=NOTE)

    def __str__(self):
        return self.title

    class Meta:
        unique_together = ['subject', 'title', 'note_type']


# College Paper Model - Old Paper + Solution of one College Subject
class CollegePaper(models.Model):
    subject = models.ForeignKey(CollegeSubject, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    year = models.IntegerField()
    pdf = models.FileField(upload_to='pdfs/')
    solution_pdf = models.FileField(upload_to='pdfs/', null=True, blank=True)

    def __str__(self):
        return self.title

    class Meta:
        unique_together = ['subject', 'title', 'year']