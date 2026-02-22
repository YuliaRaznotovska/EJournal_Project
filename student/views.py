from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View

from common.models import Lesson, StudentHomework
from common.tools import check_user_group


def student_page(request):
    return 'ok'

def student_lessons(request):
    return 'ok'

def student_specific_lesson(request, lesson_id):
    return 'ok'

@method_decorator(check_user_group('Student'), name='dispatch')
class SubmitHomework(View):
    template_name = 'submit_homework.html'
    def get(self, request, lesson_id):
        lesson = Lesson.objects.get(id=lesson_id)
        homework = Lesson.objects.get(id=lesson_id).homework
        homework_grade = StudentHomework.objects.get(student=request.user, lesson=lesson).grade
        homework_text = StudentHomework.objects.get(student=request.user, lesson=lesson).text_data
        return render(request, self.template_name,
                      {'lesson': lesson, 'homework': homework, 'homework_grade': homework_grade, 'homework_text': homework_text})

    def post(self, request, lesson_id):
        lesson = Lesson.objects.get(id=lesson_id)
        student = request.user
        text_data = request.POST.get("text_area")
        if not text_data:
            return render(request, self.template_name, {
                'lesson': lesson,
                'homework': lesson.homework,
                'error': 'Homework cannot be empty'
            })
        StudentHomework.objects.update_or_create(student=student, lesson=lesson, defaults={'text_data': text_data})
        return redirect('submit_homework', lesson_id=lesson_id)


