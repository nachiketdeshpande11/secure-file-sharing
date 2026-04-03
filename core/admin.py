from django.contrib import admin
from .models import UploadedFile, FileAccessLog


@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    list_display = ['original_name', 'owner', 'file_size', 'is_public', 'download_count', 'uploaded_at']
    list_filter = ['is_public', 'uploaded_at']
    search_fields = ['original_name', 'owner__username']
    readonly_fields = ['id', 'share_token', 'uploaded_at', 'updated_at', 'download_count']
    ordering = ['-uploaded_at']


@admin.register(FileAccessLog)
class FileAccessLogAdmin(admin.ModelAdmin):
    list_display = ['file', 'accessed_by', 'action', 'ip_address', 'accessed_at']
    list_filter = ['action', 'accessed_at']
    readonly_fields = ['file', 'accessed_by', 'ip_address', 'action', 'accessed_at']
