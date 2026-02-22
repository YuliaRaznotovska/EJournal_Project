from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View

from common.models import Lesson, LessonVisits, Grades, StudentHomework
from teacher.forms import LessonForm
from common.tools import check_user_group


def teacher_page(request):
    return "ok"

@method_decorator(check_user_group('Teacher'), name='dispatch')
class TeacherLessonForm(View):
    form = LessonForm
    template_name = 'teacher_lessons.html'

    def get(self, request):
        lessons = Lesson.objects.filter(teacher=request.user)
        return render(request, self.template_name, {'form': self.form, 'lessons': lessons})

    def post(self, request):
        form = self.form(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.teacher = request.user
            lesson.save()
            return redirect('teacher_lessons')
        return render(request, self.template_name, {'form': form})

@method_decorator(check_user_group('Teacher'), name='dispatch')
class TeacherSpecificLesson(View):
    template_name = 'teacher_specific_lesson.html'

    def get(self, request, lesson_id):
        lesson = Lesson.objects.get(id=lesson_id, teacher=request.user)
        school_class_id = lesson.school_class.id
        students = User.objects.filter(groups__name='Student', studentclass__school_class_id=school_class_id)
        absent_students = User.objects.filter(lessonvisits__lesson=lesson)
        return render(request, self.template_name, {'lesson': lesson, 'students': students, 'absent_students': absent_students})

    def post(self, request, lesson_id):
        lesson = Lesson.objects.get(id=lesson_id, teacher=request.user)
        LessonVisits.objects.filter(lesson=lesson).delete()
        absent_students_id = request.POST.getlist('absent_students')
        for absent_student_id in absent_students_id:
            student = User.objects.get(id=absent_student_id)
            LessonVisits.objects.create(lesson=lesson, student=student)
        return redirect('teacher_specific_lesson', lesson_id=lesson_id)

@method_decorator(check_user_group('Teacher'), name='dispatch')
class LessonAbsence(View):
    template_name_absent_students = 'teacher_specific_lesson_absent_students.html'
    def get(self, request, lesson_id):
        lesson = Lesson.objects.get(id=lesson_id, teacher=request.user)
        school_class_id = lesson.school_class.id
        students = User.objects.filter(groups__name='Student', studentclass__school_class_id=school_class_id)
        absent_students = User.objects.filter(lessonvisits__lesson=lesson)
        return render(request, self.template_name_absent_students, {'lesson': lesson, 'students': students, 'absent_students': absent_students})

@method_decorator(check_user_group('Teacher'), name='dispatch')
class Grade(View):
    template_name = 'teacher_grades.html'
    def get(self, request, lesson_id):
        lesson = Lesson.objects.get(id=lesson_id, teacher=request.user)
        school_class_id = lesson.school_class.id
        students = User.objects.filter(groups__name='Student', studentclass__school_class_id=school_class_id)
        absent_students = User.objects.filter(lessonvisits__lesson=lesson)
        grades = Grades.objects.filter(lesson=lesson)
        return render(request, self.template_name,
                      {'lesson': lesson, 'students': students, 'absent_students': absent_students, 'grades': grades})

    def post(self, request, lesson_id):
        lesson = Lesson.objects.get(id=lesson_id, teacher=request.user)
        school_class_id = lesson.school_class.id
        students = User.objects.filter(groups__name='Student', studentclass__school_class_id=school_class_id)
        for student in students:
            student_grade = request.POST.get(f'student_{student.id}')
            if student_grade:
                student.grade = int(student_grade)
                Grades.objects.update_or_create(student=student, lesson=lesson, defaults={'grade': student_grade})
        return redirect('grade', lesson_id=lesson_id)

@method_decorator(check_user_group('Teacher'), name='dispatch')
class CheckStudentHomework(View):
    template_name = 'teacher_check_student_homework.html'
    def get(self, request, lesson_id, student_id):
        lesson = Lesson.objects.get(id=lesson_id, teacher=request.user)
        student = User.objects.get(id=student_id, groups__name='Student')
        student_homework = StudentHomework.objects.get(lesson=lesson, student=student)
        return render(request, self.template_name, {'lesson': lesson, 'student': student, 'student_homework': student_homework})

    def post(self, request, lesson_id, student_id):
        lesson = Lesson.objects.get(id=lesson_id, teacher=request.user)
        student = User.objects.get(id=student_id, groups__name='Student')
        student_homework = StudentHomework.objects.get(lesson=lesson, student=student)
        homework_grade = request.POST.get('grade')
        if homework_grade:
            student_homework.grade = int(homework_grade)
            student_homework.save()
        return redirect('check_student_homework', lesson_id=lesson_id, student_id=student_id)
