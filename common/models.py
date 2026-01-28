from django.db import models
from django.db.models import CASCADE


class Subject(models.Model):
    name = models.CharField(max_length=200)

class SchoolClass(models.Model):
    start_year = models.IntegerField()
    letter = models.CharField(max_length=1)

class StudentClass(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE)
    school_class = models.ForeignKey('SchoolClass', on_delete=CASCADE)

class Contacts(models.Model):
    phone = models.CharField(max_length=15)
    user = models.ForeignKey('auth.User', on_delete=CASCADE)

class Lesson(models.Model):
    subject = models.ForeignKey('Subject', on_delete=CASCADE)
    lesson_date = models.DateField()
    teacher = models.ForeignKey('auth.User', on_delete=CASCADE)
    lesson_name = models.CharField(max_length=200)
    description = models.TextField()
    homework = models.TextField()
    school_class = models.ForeignKey('SchoolClass', on_delete=CASCADE)

class Files(models.Model):
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE)
    file_path = models.FileField(upload_to='files/')

class Grades(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE, related_name='grades_as_student')
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE)
    teacher = models.ForeignKey('auth.User', on_delete=CASCADE, related_name='grades_as_teacher')

class StudentHomework(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE)
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE)
    text_data = models.TextField()
    grade = models.ForeignKey('Grades', on_delete=CASCADE)

class LessonVisits(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE)
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE)