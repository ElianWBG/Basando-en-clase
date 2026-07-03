from django.contrib import admin
from django.urls import path
from tasks import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.HomeView.as_view(), name='home'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('tasks/', views.TaskListView.as_view(), name='tasks'),
    path('tasks_complete/', views.TaskCompleteListView.as_view(), name='task_complete'),
    path('tasks/create/', views.TaskCreateView.as_view(), name='create_task'),
    path('tasks/<int:pk>/', views.TaskDetailUpdateView.as_view(), name='task_detail'),
    path('tasks/<int:pk>/complete', views.TaskCompleteView.as_view(), name='complete_task'),
    path('tasks/<int:pk>/delete', views.TaskDeleteView.as_view(), name='delete_task'),
    path('logout/', views.SignOutView.as_view(), name='logout'),
    path('signin/', views.SignInView.as_view(), name='signin'),
]
