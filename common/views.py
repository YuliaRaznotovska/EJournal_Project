from django.contrib import auth
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from common.tools import *


def login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = auth.authenticate(username=username, password=password)
        if user is not None:
            auth.login(request, user)
            return redirect('user_view', user_id=user.id)
        else:
            return render(request, 'login.html')
    else:
        return render(request, 'login.html')


def logout(request):
    return redirect('login')


def register(request):
    if request.method == "POST":
        username = request.POST['username']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        password = request.POST['password']
        email = request.POST['email']
        user = User.objects.create_user(username=username, first_name=first_name, last_name=last_name,
                                        password=password, email=email)
        user.save()
        return redirect('login')
    else:
        return render(request, "register.html")


@login_required(login_url='login')
@check_user_group('Student', 'Teacher', 'Parent')
def user_view(request, user_id):
    user = User.objects.get(id=user_id)
    user_group = user.groups.all()[0]
    context = {'user': user,
               'user_group': user_group
               }
    if user_group.name == 'Student':
        template = 'student_view.html'
    elif user_group.name == 'Teacher':
        template = 'teacher_view.html'
    else:
        template = 'parent_view.html'
    return render(request, template, context)
