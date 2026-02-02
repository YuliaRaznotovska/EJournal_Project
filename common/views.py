from django.contrib import auth
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from common.tools import *
from common.forms import RegisterForm, LoginForm

def login(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = auth.authenticate(username=form.cleaned_data['login'], password=form.cleaned_data['password'])
            if user is not None:
                auth.login(request, user)
                return redirect('user_view', user_id=user.id)
        else:
            form.add_error(None, "Invalid login or password")
        context = {'form': form}
        return render(request, 'login.html', context)
    else:
        form = LoginForm()
        context = {'form': form}
        return render(request, 'login.html', context)


def logout(request):
    return redirect('login')


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = RegisterForm()
    context = {'form': form}
    return render(request, "register.html", context)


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
