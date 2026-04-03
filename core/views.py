from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404, JsonResponse
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
import os
import mimetypes

from .models import UploadedFile, FileAccessLog
from .forms import RegisterForm, LoginForm, FileUploadForm


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = RegisterForm()

    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


@login_required
def dashboard(request):
    user_files = UploadedFile.objects.filter(owner=request.user)

    # Stats
    total_files = user_files.count()
    total_size = user_files.aggregate(Sum('file_size'))['file_size__sum'] or 0
    total_downloads = user_files.aggregate(Sum('download_count'))['download_count__sum'] or 0
    recent_files = user_files[:5]

    # Recent activity (last 7 days)
    week_ago = timezone.now() - timedelta(days=7)
    recent_uploads = user_files.filter(uploaded_at__gte=week_ago).count()

    def human_size(size):
        if size < 1024:
            return f"{size} B"
        elif size < 1024 ** 2:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 ** 3:
            return f"{size / 1024 ** 2:.1f} MB"
        return f"{size / 1024 ** 3:.1f} GB"

    context = {
        'total_files': total_files,
        'total_size': human_size(total_size),
        'total_downloads': total_downloads,
        'recent_uploads': recent_uploads,
        'recent_files': recent_files,
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def file_list(request):
    query = request.GET.get('q', '')
    file_type = request.GET.get('type', '')
    sort = request.GET.get('sort', '-uploaded_at')

    files = UploadedFile.objects.filter(owner=request.user)

    if query:
        files = files.filter(original_name__icontains=query)

    if file_type == 'image':
        files = files.filter(original_name__iregex=r'\.(jpg|jpeg|png|gif|webp)$')
    elif file_type == 'document':
        files = files.filter(original_name__iregex=r'\.(pdf|doc|docx|txt|csv|xlsx)$')
    elif file_type == 'archive':
        files = files.filter(original_name__iregex=r'\.(zip|rar|tar|gz)$')
    elif file_type == 'video':
        files = files.filter(original_name__iregex=r'\.(mp4|avi|mov|mkv)$')

    valid_sorts = ['-uploaded_at', 'uploaded_at', 'original_name', '-original_name', '-file_size', '-download_count']
    if sort in valid_sorts:
        files = files.order_by(sort)

    context = {
        'files': files,
        'query': query,
        'file_type': file_type,
        'sort': sort,
        'total_count': files.count(),
    }
    return render(request, 'core/file_list.html', context)


@login_required
def upload_file(request):
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded = request.FILES['file']
            file_obj = UploadedFile(
                owner=request.user,
                original_name=uploaded.name,
                file=uploaded,
                file_size=uploaded.size,
                file_type=uploaded.content_type or '',
                description=form.cleaned_data.get('description', ''),
                is_public=form.cleaned_data.get('is_public', False),
            )
            file_obj.save()
            messages.success(request, f'"{uploaded.name}" uploaded successfully!')
            return redirect('file_list')
        else:
            messages.error(request, 'Upload failed. Please check the file and try again.')
    else:
        form = FileUploadForm()

    return render(request, 'core/upload.html', {'form': form})


@login_required
def download_file(request, file_id):
    file_obj = get_object_or_404(UploadedFile, id=file_id, owner=request.user)

    if not file_obj.file or not os.path.exists(file_obj.file.path):
        raise Http404("File not found on server.")

    # Log access
    FileAccessLog.objects.create(
        file=file_obj,
        accessed_by=request.user,
        ip_address=get_client_ip(request),
        action='download'
    )

    # Increment download count
    file_obj.download_count += 1
    file_obj.save(update_fields=['download_count'])

    mime_type, _ = mimetypes.guess_type(file_obj.original_name)
    mime_type = mime_type or 'application/octet-stream'

    response = FileResponse(
        open(file_obj.file.path, 'rb'),
        content_type=mime_type,
        as_attachment=True,
        filename=file_obj.original_name,
    )
    return response


@login_required
def delete_file(request, file_id):
    file_obj = get_object_or_404(UploadedFile, id=file_id, owner=request.user)

    if request.method == 'POST':
        file_name = file_obj.original_name
        # Delete physical file
        if file_obj.file and os.path.exists(file_obj.file.path):
            os.remove(file_obj.file.path)
        file_obj.delete()
        messages.success(request, f'"{file_name}" has been deleted.')
        return redirect('file_list')

    return render(request, 'core/confirm_delete.html', {'file': file_obj})


@login_required
def toggle_public(request, file_id):
    file_obj = get_object_or_404(UploadedFile, id=file_id, owner=request.user)
    file_obj.is_public = not file_obj.is_public
    file_obj.save(update_fields=['is_public'])
    status = 'public' if file_obj.is_public else 'private'
    messages.success(request, f'"{file_obj.original_name}" is now {status}.')
    return redirect('file_list')


def shared_file(request, share_token):
    """Public share link view."""
    file_obj = get_object_or_404(UploadedFile, share_token=share_token, is_public=True)

    if request.method == 'POST':
        if not os.path.exists(file_obj.file.path):
            raise Http404("File not found.")

        FileAccessLog.objects.create(
            file=file_obj,
            accessed_by=request.user if request.user.is_authenticated else None,
            ip_address=get_client_ip(request),
            action='download'
        )
        file_obj.download_count += 1
        file_obj.save(update_fields=['download_count'])

        mime_type, _ = mimetypes.guess_type(file_obj.original_name)
        mime_type = mime_type or 'application/octet-stream'
        response = FileResponse(
            open(file_obj.file.path, 'rb'),
            content_type=mime_type,
            as_attachment=True,
            filename=file_obj.original_name,
        )
        return response

    return render(request, 'core/shared_file.html', {'file': file_obj})


@login_required
def profile(request):
    user_files = UploadedFile.objects.filter(owner=request.user)
    total_files = user_files.count()
    total_size = user_files.aggregate(Sum('file_size'))['file_size__sum'] or 0
    total_downloads = user_files.aggregate(Sum('download_count'))['download_count__sum'] or 0

    def human_size(size):
        if size < 1024: return f"{size} B"
        elif size < 1024**2: return f"{size/1024:.1f} KB"
        elif size < 1024**3: return f"{size/1024**2:.1f} MB"
        return f"{size/1024**3:.1f} GB"

    context = {
        'total_files': total_files,
        'total_size': human_size(total_size),
        'total_downloads': total_downloads,
    }
    return render(request, 'core/profile.html', context)
