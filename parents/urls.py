from django.urls import path

from . import views

urlpatterns = [
    path('', views.parents_page, name='parents_page'),
    path('student/<student_id>', views.parent_student, name='parent_student'),
    path('lesson/<lesson_id>', views.student_lesson_for_parent, name='student_lesson_for_parent'),
]