from django.db import models
from django.contrib.auth.models import User
import uuid
import os


def user_upload_path(instance, filename):
    """Store files in user-specific directories with UUID names."""
    ext = os.path.splitext(filename)[1]
    new_filename = f"{uuid.uuid4().hex}{ext}"
    return os.path.join('uploads', str(instance.owner.id), new_filename)


class UploadedFile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='files')
    original_name = models.CharField(max_length=255)
    file = models.FileField(upload_to=user_upload_path)
    file_size = models.BigIntegerField(default=0)  # bytes
    file_type = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    download_count = models.IntegerField(default=0)
    is_public = models.BooleanField(default=False)
    share_token = models.UUIDField(default=uuid.uuid4, unique=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.original_name} ({self.owner.username})"

    def get_file_size_display(self):
        """Return human-readable file size."""
        size = self.file_size
        if size < 1024:
            return f"{size} B"
        elif size < 1024 ** 2:
            return f"{size / 1024:.1f} KB"
        elif size < 1024 ** 3:
            return f"{size / 1024 ** 2:.1f} MB"
        else:
            return f"{size / 1024 ** 3:.1f} GB"

    def get_icon(self):
        """Return icon class based on file type."""
        name = self.original_name.lower()
        if name.endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg')):
            return 'image'
        elif name.endswith(('.pdf',)):
            return 'pdf'
        elif name.endswith(('.doc', '.docx')):
            return 'word'
        elif name.endswith(('.xls', '.xlsx', '.csv')):
            return 'excel'
        elif name.endswith(('.zip', '.rar', '.tar', '.gz')):
            return 'archive'
        elif name.endswith(('.mp4', '.avi', '.mov', '.mkv')):
            return 'video'
        elif name.endswith(('.mp3', '.wav', '.flac')):
            return 'audio'
        elif name.endswith(('.txt', '.md', '.log')):
            return 'text'
        else:
            return 'file'


class FileAccessLog(models.Model):
    file = models.ForeignKey(UploadedFile, on_delete=models.CASCADE, related_name='access_logs')
    accessed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    action = models.CharField(max_length=20, choices=[
        ('download', 'Download'),
        ('view', 'View'),
        ('share', 'Share'),
    ])
    accessed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-accessed_at']
