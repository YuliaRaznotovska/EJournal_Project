from django.urls import path

from . import views

urlpatterns = [
    path('', views.teacher_page, name='teacher_page'),
    path('lessons/', views.TeacherLessonForm.as_view(), name='teacher_lessons'),
    path('lessons/<lesson_id>/', views.TeacherSpecificLesson.as_view(), name='teacher_specific_lesson'),
    path('lessons/<lesson_id>/absence/', views.LessonAbsence.as_view(), name='lesson_absence'),
    path('lessons/<lesson_id>/grade/', views.Grade.as_view(), name='grade'),
    path('lessons/<lesson_id>/homework/<student_id>/', views.CheckStudentHomework.as_view(), name='check_student_homework'),
]