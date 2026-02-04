from django.contrib import auth
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.views import View

from common.tools import *
from common.forms import RegisterForm, LoginForm


class LoginView(View):
    form = LoginForm
    template_name = 'login.html'

    def get(self, request):
        return render(request, self.template_name, {'form': self.form})

    def post(self, request):
        form = self.form(request.POST)
        if form.is_valid():
            user = auth.authenticate(username=form.cleaned_data['login'], password=form.cleaned_data['password'])
            if user is not None:
                auth.login(request, user)
                return redirect('user_view', user_id=user.id)
        else:
            form.add_error(None, "Invalid login or password")
        return render(request, self.template_name, {'form': form})


def logout(request):
    auth.logout(request)
    return redirect('login')


class RegisterView(View):
    form = RegisterForm
    template_name = 'register.html'

    def get(self, request):
        return render(request, self.template_name, {'form': self.form})

    def post(self, request):
        form = self.form(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
        return render(request, self.template_name, {'form': form})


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
