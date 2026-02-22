from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import CASCADE


class Subject(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name

class SchoolClass(models.Model):
    start_year = models.IntegerField()
    letter = models.CharField(max_length=1)

    def __str__(self):
        return f'{self.letter} class {self.start_year}'

    def __repr__(self):
        return f'{self.letter} class {self.start_year}'

class StudentClass(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE)
    school_class = models.ForeignKey('SchoolClass', on_delete=CASCADE)

    def __repr__(self):
        return f'{self.student.username} {self.school_class.letter} --> {self.school_class.start_year}'

    def __str__(self):
        return f'{self.student.username} {self.school_class.letter} --> {self.school_class.start_year}'

class Contacts(models.Model):
    phone = models.CharField(max_length=15)
    user = models.ForeignKey('auth.User', on_delete=CASCADE)

    def __str__(self):
        return f'{self.user.username}'

class Lesson(models.Model):
    subject = models.ForeignKey('Subject', on_delete=CASCADE)
    lesson_date = models.DateField()
    teacher = models.ForeignKey('auth.User', on_delete=CASCADE)
    lesson_name = models.CharField(max_length=200)
    description = models.TextField()
    homework = models.TextField()
    school_class = models.ForeignKey('SchoolClass', on_delete=CASCADE)

    def __str__(self):
        return f'{self.subject} - {self.lesson_name} {self.lesson_date}; {self.teacher} in {self.school_class}'

class Files(models.Model):
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE)
    file_path = models.FileField(upload_to='files/')

class Grades(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE, related_name='grades_as_student')
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE, related_name='grades')
    grade = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)], null=True, blank=True)

    class Meta:
        unique_together = ('student', 'lesson')
        ordering = ['lesson', 'student']

    def __str__(self):
        return f'{self.student} {self.lesson} - {self.grade}'

class StudentHomework(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE)
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE)
    text_data = models.TextField()
    grade = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        null=True, blank=True
    )

    class Meta:
        unique_together = ('student', 'lesson')
        ordering = ['lesson', 'student']

    def __str__(self):
        return f'{self.student} {self.lesson} - {self.grade}'

class LessonVisits(models.Model):
    student = models.ForeignKey('auth.User', on_delete=CASCADE)
    lesson = models.ForeignKey('Lesson', on_delete=CASCADE)

    def __str__(self):
        return f'{self.student} - {self.lesson}'