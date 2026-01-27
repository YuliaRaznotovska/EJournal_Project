from django.shortcuts import render

def teacher_page(request):
    return "ok"

def teacher_lessons(request):
    return "ok"

def teacher_specific_lesson(request, lesson_id):
    return "ok"

def lesson_absence(request, lesson_id):
    return "ok"

def grade(request, lesson_id):
    return "ok"

def check_student_homework(request, lesson_id, homework_id):
    return "ok"
