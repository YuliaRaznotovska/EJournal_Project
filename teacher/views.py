from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.views import View

from common.models import Lesson, LessonVisits
from teacher.forms import LessonForm


def teacher_page(request):
    return "ok"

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


def lesson_absence(request, lesson_id):
    return "ok"

def grade(request, lesson_id):
    return "ok"

def check_student_homework(request, lesson_id, homework_id):
    return "ok"
