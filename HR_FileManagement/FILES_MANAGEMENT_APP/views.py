import os
from django.conf import settings
from django.http import HttpResponse, Http404
from django.contrib.admin.views.decorators import staff_member_required
import mimetypes

from django.http import HttpResponse, Http404
from django.contrib.auth.decorators import login_required
from cryptography.fernet import Fernet
from django.conf import settings
from django.shortcuts import get_object_or_404
from .models import EmployeeDocument

@staff_member_required(login_url='/') 
@login_required# Papayagan ang Staff at Admin. Pag hindi, balik sa login.
def protected_serve(request, path):
    # 1. Kunin ang full path ng file sa media folder
    document_root = os.path.abspath(settings.MEDIA_ROOT)
    file_path = os.path.abspath(os.path.join(document_root, path))

    # 2. SECURITY: Siguraduhin na ang file ay nasa loob lang ng media folder
    # Para hindi ma-access ang ibang files sa computer mo (Path Traversal Protection)
    if not file_path.startswith(document_root):
        raise Http404

    # 3. I-check kung nage-exist ang file
    if os.path.exists(file_path) and os.path.isfile(file_path):
        content_type, encoding = mimetypes.guess_type(file_path)
        content_type = content_type or 'application/octet-stream'

        # 4. Buksan at i-serve ang file
        with open(file_path, 'rb') as f:
            return HttpResponse(f.read(), content_type=content_type)
    
    raise Http404

