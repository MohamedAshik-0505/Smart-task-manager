from django.shortcuts import render, redirect
from .models import Task
from .forms import TaskForm
from django.contrib.auth.decorators import login_required

@login_required
def create_task(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('create_task')
    else:
        form = TaskForm()

    return render(request, 'tasks/create_task.html', {'form': form})


from .models import Task

@login_required
def task_list(request):
    tasks = Task.objects.filter(user=request.user)

    # Search
    search_query = request.GET.get('search')
    if search_query:
        tasks = tasks.filter(title__icontains=search_query)

    # Filter by Status
    status = request.GET.get('status')
    if status:
        tasks = tasks.filter(status=status)

    # Filter by Priority
    priority = request.GET.get('priority')
    if priority:
        tasks = tasks.filter(priority=priority)

    context = {
        'tasks': tasks
    }

    return render(request, 'tasks/task_list.html', context)

from django.shortcuts import get_object_or_404

@login_required
def update_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('task_list')
    else:
        form = TaskForm(instance=task)

    return render(request, 'tasks/create_task.html', {'form': form})


@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == "POST":
        task.delete()
        return redirect('task_list')

    return render(request, 'tasks/delete_confirm.html', {'task': task})


from django.utils import timezone

@login_required
def dashboard(request):
    tasks = Task.objects.filter(user=request.user)

    total = tasks.count()
    completed = tasks.filter(status='Completed').count()
    pending = tasks.filter(status='Pending').count()
    in_progress = tasks.filter(status='In Progress').count()
    overdue = tasks.filter(
        due_date__lt=timezone.now().date(),
        status='Pending'
    ).count()

    context = {
        'total': total,
        'completed': completed,
        'pending': pending,
        'in_progress': in_progress,
        'overdue': overdue,
    }

    return render(request, 'tasks/dashboard.html', context)