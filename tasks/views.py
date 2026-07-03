from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView, ListView, CreateView, UpdateView

from .forms import TaskForm
from .models import Task


class HomeView(TemplateView):
    template_name = 'home.html'


class SignUpView(CreateView):
    """Registro de usuario usando el formulario nativo de Django."""
    form_class = UserCreationForm
    template_name = 'signup.html'
    success_url = reverse_lazy('tasks')

    def form_valid(self, form):
        if self.request.POST.get('password1') != self.request.POST.get('password2'):
            return self.render_to_response(
                self.get_context_data(form=form, error='password do not match')
            )
        try:
            user = User.objects.create_user(
                username=self.request.POST['username'],
                password=self.request.POST['password1'],
            )
            login(self.request, user)
            return redirect(self.success_url)
        except IntegrityError:
            return self.render_to_response(
                self.get_context_data(form=form, error='User already exists')
            )


class SignInView(LoginView):
    """Inicio de sesion usando la vista generica de autenticacion de Django."""
    template_name = 'signin.html'
    authentication_form = AuthenticationForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy('tasks').__str__()

    def form_invalid(self, form):
        context = self.get_context_data(form=form, error='Username or password is sincorrect')
        return self.render_to_response(context)


class SignOutView(LogoutView):
    next_page = reverse_lazy('home')


class TaskListView(LoginRequiredMixin, ListView):
    """Tareas pendientes del usuario autenticado."""
    model = Task
    template_name = 'tasks.html'
    context_object_name = 'tasks'
    extra_context = {'page_title': 'TASKS PENDING'}

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user, datecompleted__isnull=True)


class TaskCompleteListView(LoginRequiredMixin, ListView):
    """Tareas ya completadas del usuario autenticado."""
    model = Task
    template_name = 'tasks.html'
    context_object_name = 'tasks'
    extra_context = {'page_title': 'TASKS COMPLETED'}

    def get_queryset(self):
        return Task.objects.filter(
            user=self.request.user, datecompleted__isnull=False
        ).order_by('-datecompleted')


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'create_task.html'
    success_url = reverse_lazy('tasks')

    def form_valid(self, form):
        try:
            new_task = form.save(commit=False)
            new_task.user = self.request.user
            new_task.save()
            return redirect(self.success_url)
        except ValueError:
            return self.render_to_response(
                self.get_context_data(form=form, error='Please provide valida data')
            )


class TaskDetailUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'task_detail.html'
    context_object_name = 'task'
    success_url = reverse_lazy('tasks')

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

    def form_valid(self, form):
        try:
            form.save()
            return redirect(self.success_url)
        except ValueError:
            return self.render_to_response(
                self.get_context_data(form=form, error='Error updating task')
            )


class TaskCompleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(Task, pk=pk, user=request.user)
        task.datecompleted = timezone.now()
        task.save()
        return redirect('tasks')


class TaskDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(Task, pk=pk, user=request.user)
        task.delete()
        return redirect('tasks')
