from django.contrib.auth.models import User, Group
from django.test import TestCase

from common.models import Lesson, Subject, SchoolClass, StudentClass, LessonVisits, Grades, StudentHomework


class TestTeacherLessonCreation(TestCase):
    fixtures = ['fixture']

    def test_teacher_access_lesson_creation_success(self):
        teacher_group = Group.objects.get(name='Teacher')
        user_teacher = User.objects.create_user(username='test_teacher', password='test_password')
        user_teacher.groups.add(teacher_group)
        self.client.force_login(user_teacher)
        response = self.client.get('/teacher/lessons/')
        self.assertEqual(response.status_code, 200)

    def test_student_access_lesson_page_creation_fail(self):
        student_group = Group.objects.get(name='Student')
        user_student = User.objects.create_user(username='test_student', password='test_password')
        user_student.groups.add(student_group)
        self.client.force_login(user_student)
        response = self.client.get('/teacher/lessons/')
        self.assertEqual(response.status_code, 403)

    def test_parent_access_lesson_page_creation_fail(self):
        parent_group = Group.objects.get(name='Parent')
        user_parent = User.objects.create_user(username='test_parent', password='test_password')
        user_parent.groups.add(parent_group)
        self.client.force_login(user_parent)
        response = self.client.get('/teacher/lessons/')
        self.assertEqual(response.status_code, 403)

    def test_specific_lesson_belongs_to_teacher(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher_a = User.objects.create_user(username='teacher_a', password='test_password')
        teacher_a.groups.add(teacher_group)
        self.client.force_login(teacher_a)
        teacher_b = User.objects.create_user(username='teacher_b', password='test_password')
        teacher_b.groups.add(teacher_group)
        subject_1 = Subject.objects.create(name='English')
        subject_2 = Subject.objects.create(name='Maths')
        school_class = SchoolClass.objects.create(start_year=2020, letter='A')
        teacher_a_lesson_1 = Lesson.objects.create(subject=subject_1, lesson_date='2021-01-01', teacher=teacher_a,
                                                   lesson_name='Lesson 1', school_class=school_class)
        teacher_a_lesson_2 = Lesson.objects.create(subject=subject_2, lesson_date='2021-01-02', teacher=teacher_a,
                                                   lesson_name='Lesson 2', school_class=school_class)
        teacher_b_lesson = Lesson.objects.create(subject=subject_1, lesson_date='2021-01-03', teacher=teacher_b,
                                                 lesson_name='Lesson 3', school_class=school_class)
        response = self.client.get(f'/teacher/lessons/')
        self.assertEqual(response.status_code, 200)
        lessons = response.context['lessons']
        self.assertEqual(len(lessons), 2)
        for lesson in lessons:
            self.assertEqual(lesson.teacher, teacher_a)

    def test_lesson_creation_success(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        subject = Subject.objects.create(name='English')
        school_class = SchoolClass.objects.create(start_year=2020, letter='A')
        lesson = {'subject': subject.pk, 'lesson_date': '2021-01-01', 'teacher': teacher, 'lesson_name': 'Lesson 1',
                  'description': 'some lesson', 'homework': 'some homework', 'school_class': school_class.pk}
        response = self.client.post(f'/teacher/lessons/', lesson)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Lesson.objects.filter(teacher=teacher, lesson_name='Lesson 1').exists(), True)

    def test_lesson_creation_form_not_valid(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        lessons_before = Lesson.objects.count()
        response = self.client.post(f'/teacher/lessons/', {})
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(response.status_code, 302)
        self.assertTrue(response.context['form'].errors)
        self.assertEqual(Lesson.objects.count(), lessons_before)
        self.assertFalse(Lesson.objects.filter(teacher=teacher).exists())

class TestTeacherSpecificLesson(TestCase):
    fixtures = ['fixture']
    def test_teacher_access_specific_lesson_success(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        subject = Subject.objects.create(name='English')
        school_class = SchoolClass.objects.create(start_year=2020, letter='A')
        lesson = Lesson.objects.create(subject=subject, lesson_date='2021-01-01', teacher=teacher, lesson_name='Lesson 1', school_class=school_class)
        response = self.client.get(f'/teacher/lessons/{lesson.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['lesson'], lesson)
        self.assertEqual(lesson.teacher, teacher)

    def test_students_belong_to_specific_lesson(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        school_class_1 = SchoolClass.objects.create(start_year=2020, letter='A')
        school_class_2 = SchoolClass.objects.create(start_year=2020, letter='B')
        subject = Subject.objects.create(name='English')
        lesson = Lesson.objects.create(subject=subject, lesson_date='2021-01-01', teacher=teacher, lesson_name='Lesson 1', school_class=school_class_1)
        student_group = Group.objects.get(name='Student')
        student_a_1 = User.objects.create_user(username='student_a_1', password='test_password')
        student_a_1.groups.add(student_group)
        student_a_2 = User.objects.create_user(username='student_a_2', password='test_password')
        student_a_2.groups.add(student_group)
        student_b = User.objects.create_user(username='student_b', password='test_password')
        student_b.groups.add(student_group)
        StudentClass.objects.create(student=student_a_1, school_class=school_class_1)
        StudentClass.objects.create(student=student_a_2, school_class=school_class_1)
        StudentClass.objects.create(student=student_b, school_class=school_class_2)
        response = self.client.get(f'/teacher/lessons/{lesson.pk}/')
        self.assertEqual(response.status_code, 200)
        students = response.context['students']
        self.assertEqual(students.count(), 2)
        self.assertIn(student_a_1, students)
        self.assertIn(student_a_2, students)
        self.assertNotIn(student_b, students)


class TestStudentAbsence(TestCase):
    fixtures = ['fixture']
    def test_student_absence(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        school_class = SchoolClass.objects.create(start_year=2020, letter='A')
        subject = Subject.objects.create(name='English')
        lesson = Lesson.objects.create(subject=subject, lesson_date='2021-01-01', teacher=teacher, lesson_name='Lesson 1', school_class=school_class)
        student_group = Group.objects.get(name='Student')
        student_a = User.objects.create_user(username='student_a', password='test_password')
        student_a.groups.add(student_group)
        StudentClass.objects.create(student=student_a, school_class=school_class)
        student_b = User.objects.create_user(username='student_b', password='test_password')
        student_b.groups.add(student_group)
        StudentClass.objects.create(student=student_b, school_class=school_class)
        student_c = User.objects.create_user(username='student_c', password='test_password')
        student_c.groups.add(student_group)
        StudentClass.objects.create(student=student_c, school_class=school_class)
        LessonVisits.objects.create(lesson=lesson, student=student_a)
        LessonVisits.objects.create(lesson=lesson, student=student_c)
        response = self.client.get(f'/teacher/lessons/{lesson.pk}/')
        self.assertEqual(response.status_code, 200)
        absent_students = response.context['absent_students']
        self.assertEqual(absent_students.count(), 2)
        self.assertIn(student_a, absent_students)
        self.assertIn(student_c, absent_students)
        self.assertNotIn(student_b, absent_students)


class TestGrade(TestCase):
    fixtures = ['fixture']
    def test_grade_creation(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        school_class_a = SchoolClass.objects.create(start_year=2020, letter='A')
        subject = Subject.objects.create(name='English')
        lesson = Lesson.objects.create(subject=subject, lesson_date='2021-01-01', teacher=teacher, lesson_name='Lesson 1', school_class=school_class_a)
        school_class_b = SchoolClass.objects.create(start_year=2020, letter='B')
        student_a = User.objects.create_user(username='student_a', password='test_password')
        StudentClass.objects.create(student=student_a, school_class=school_class_a)
        student_b = User.objects.create_user(username='student_b', password='test_password')
        StudentClass.objects.create(student=student_b, school_class=school_class_b)
        grades = Grades.objects.create(lesson=lesson, student=student_a, grade=10)
        self.assertTrue(Grades.objects.filter(lesson=lesson, student=student_a).exists())
        self.assertFalse(Grades.objects.filter(lesson=lesson, student=student_b).exists())

    def test_wrong_grade_creation(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        school_class = SchoolClass.objects.create(start_year=2020, letter='A')
        subject = Subject.objects.create(name='English')
        lesson = Lesson.objects.create(subject=subject, lesson_date='2021-01-01', teacher=teacher,
                                       lesson_name='Lesson 1', school_class=school_class)
        student = User.objects.create_user(username='student', password='test_password')
        StudentClass.objects.create(student=student, school_class=school_class)
        response = self.client.post(f'/teacher/lessons/{lesson.pk}/grade/', {'grade': '100'})
        self.assertFalse(Grades.objects.filter(lesson=lesson, student=student, grade=100).exists())

class TestCheckStudentHomework(TestCase):
    fixtures = ['fixture']
    def test_get_check_student_homework_page(self):
        teacher_group = Group.objects.get(name='Teacher')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        self.client.force_login(teacher)
        school_class = SchoolClass.objects.create(start_year=2020, letter='A')
        subject = Subject.objects.create(name='English')
        lesson = Lesson.objects.create(subject=subject, lesson_date='2021-01-01', teacher=teacher, lesson_name='Lesson 1', school_class=school_class)
        student = User.objects.create_user(username='student', password='test_password')
        student_group = Group.objects.get(name='Student')
        student.groups.add(student_group)
        StudentClass.objects.create(student=student, school_class=school_class)
        student_homework = StudentHomework.objects.create(lesson=lesson, student=student, text_data='my homework')
        response = self.client.get(f'/teacher/lessons/{lesson.pk}/homework/{student.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'my homework')

    def test_grade_student_homework(self):
        teacher_group = Group.objects.get(name='Teacher')
        student_group = Group.objects.get(name='Student')
        teacher = User.objects.create_user(username='teacher', password='test_password')
        teacher.groups.add(teacher_group)
        student = User.objects.create_user(username='student', password='test_password')
        student.groups.add(student_group)
        self.client.force_login(teacher)
        school_class = SchoolClass.objects.create(start_year=2020, letter='A')
        StudentClass.objects.create(student=student, school_class=school_class)
        subject = Subject.objects.create(name='English')
        lesson = Lesson.objects.create(subject=subject, lesson_date='2021-01-01', teacher=teacher, lesson_name='Lesson 1', school_class=school_class, description='some description', homework='some homework')
        student_homework = StudentHomework.objects.create(lesson=lesson, student=student, text_data='my homework')
        response = self.client.post(f'/teacher/lessons/{lesson.pk}/homework/{student.pk}/', {'grade': '8'})
        student_homework.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(student_homework.grade, 8)
