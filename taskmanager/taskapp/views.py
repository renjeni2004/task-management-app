from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta, date
import json

from .models import Task, Category
from .forms import RegisterForm, LoginForm, TaskForm, CategoryForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'taskapp/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid credentials.')
    else:
        form = LoginForm()
    return render(request, 'taskapp/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    tasks = Task.objects.filter(user=request.user)
    categories = Category.objects.filter(user=request.user)

    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    category_filter = request.GET.get('category', '')
    search_q = request.GET.get('q', '')

    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)
    if category_filter:
        tasks = tasks.filter(category_id=category_filter)
    if search_q:
        tasks = tasks.filter(Q(title__icontains=search_q) | Q(description__icontains=search_q))

    all_tasks = Task.objects.filter(user=request.user)
    today = date.today()
    overdue_count = all_tasks.filter(due_date__lt=today, status__in=['todo', 'in_progress']).count()

    context = {
        'tasks': tasks,
        'categories': categories,
        'task_form': TaskForm(request.user),
        'category_form': CategoryForm(),
        'total': all_tasks.count(),
        'todo_count': all_tasks.filter(status='todo').count(),
        'in_progress_count': all_tasks.filter(status='in_progress').count(),
        'done_count': all_tasks.filter(status='done').count(),
        'urgent_count': all_tasks.filter(priority='urgent').count(),
        'overdue_count': overdue_count,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'category_filter': category_filter,
        'search_q': search_q,
    }
    return render(request, 'taskapp/dashboard.html', context)


@login_required
def kanban_view(request):
    all_tasks = Task.objects.filter(user=request.user).select_related('category')
    context = {
        'todo_tasks': all_tasks.filter(status='todo'),
        'in_progress_tasks': all_tasks.filter(status='in_progress'),
        'done_tasks': all_tasks.filter(status='done'),
        'task_form': TaskForm(request.user),
    }
    return render(request, 'taskapp/kanban.html', context)


@login_required
def analytics_view(request):
    all_tasks = Task.objects.filter(user=request.user)
    today = date.today()

    total = all_tasks.count()
    done_count = all_tasks.filter(status='done').count()
    todo_count = all_tasks.filter(status='todo').count()
    in_progress_count = all_tasks.filter(status='in_progress').count()
    urgent_count = all_tasks.filter(priority='urgent').count()
    high_count = all_tasks.filter(priority='high').count()
    medium_count = all_tasks.filter(priority='medium').count()
    low_count = all_tasks.filter(priority='low').count()

    overdue_tasks = all_tasks.filter(due_date__lt=today, status__in=['todo', 'in_progress']).order_by('due_date')
    overdue_count = overdue_tasks.count()
    completion_rate = round((done_count / total * 100) if total > 0 else 0)

    category_stats = all_tasks.values('category__name').annotate(count=Count('id')).order_by('-count')

    # Last 7 days activity
    week_labels = []
    week_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = all_tasks.filter(created_at__date=day).count()
        week_labels.append(day.strftime('%b %d'))
        week_data.append(count)

    context = {
        'total': total,
        'done_count': done_count,
        'todo_count': todo_count,
        'in_progress_count': in_progress_count,
        'urgent_count': urgent_count,
        'high_count': high_count,
        'medium_count': medium_count,
        'low_count': low_count,
        'overdue_tasks': overdue_tasks[:8],
        'overdue_count': overdue_count,
        'completion_rate': completion_rate,
        'category_stats': category_stats,
        'week_labels': json.dumps(week_labels),
        'week_data': json.dumps(week_data),
    }
    return render(request, 'taskapp/analytics.html', context)


@login_required
def profile_view(request):
    all_tasks = Task.objects.filter(user=request.user)
    today = date.today()
    context = {
        'total': all_tasks.count(),
        'done_count': all_tasks.filter(status='done').count(),
        'overdue_count': all_tasks.filter(due_date__lt=today, status__in=['todo', 'in_progress']).count(),
    }
    return render(request, 'taskapp/profile.html', context)


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password updated successfully!')
        else:
            for error in form.errors.values():
                messages.error(request, error[0])
    return redirect('profile')


@login_required
def add_task(request):
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
        else:
            messages.error(request, 'Please fill in required fields.')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def edit_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated!')
            return redirect('dashboard')
    else:
        form = TaskForm(request.user, instance=task)
    return render(request, 'taskapp/edit_task.html', {'form': form, 'task': task})


@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.delete()
    messages.success(request, 'Task deleted.')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def update_status(request, pk):
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk, user=request.user)
        data = json.loads(request.body)
        task.status = data.get('status', task.status)
        task.save()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False})


@login_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.user = request.user
            cat.save()
            messages.success(request, f'Category "{cat.name}" added!')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


@login_required
def delete_category(request, pk):
    cat = get_object_or_404(Category, pk=pk, user=request.user)
    cat.delete()
    messages.success(request, 'Category deleted.')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))
