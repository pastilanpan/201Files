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

import os
import io
import zipfile
import tempfile
import datetime
from django.core.management import call_command
from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.apps import apps
from django.db.models import FileField
import shutil # Idagdag ito sa pinakataas ng views.py
from django.contrib import messages
from django.shortcuts import redirect

@staff_member_required
@login_required
def full_system_backup_view(request):
    try:
        date_str = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"system_backup_{date_str}.zip"
        
        # Gumawa ng temporary file sa server para di mag-crash ang memory
        temp_dir = tempfile.gettempdir()
        temp_zip_path = os.path.join(temp_dir, filename)

        with zipfile.ZipFile(temp_zip_path, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            
            # 1. DATABASE BACKUP (Human Readable)
            db_out = io.StringIO()
            # Ang indent=4 ang nagpapaganda at nagpapa-human readable sa JSON
            # In-exclude din natin ang 'admin.logentry' para hindi masama ang logs at bumigat ang backup
            call_command('dumpdata', exclude=['contenttypes', 'auth.Permission', 'admin.logentry', 'sessions'], indent=4, stdout=db_out)
            zip_file.writestr('database_backup.json', db_out.getvalue())
            
            # 2. HANAPIN LAHAT NG ACTIVE MEDIA FILES SA DATABASE
            active_files = set() # Gumamit ng 'set' para walang madobleng file
            
            # I-scan lahat ng models sa buong Django project mo
            for model in apps.get_models():
                # Hanapin kung may FileField o ImageField ang model na ito
                file_fields = [f.name for f in model._meta.fields if isinstance(f, FileField)]
                
                if file_fields:
                    for field_name in file_fields:
                        # Kunin lahat ng file paths na naka-save sa database (hindi empty)
                        file_paths = model.objects.exclude(**{field_name: ''}).exclude(**{f"{field_name}__isnull": True}).values_list(field_name, flat=True)
                        for path in file_paths:
                            if path:
                                active_files.add(str(path)) # I-save ang path sa listahan natin
            
            # 3. I-ZIP LANG ANG MGA FILES NA NASA LISTAHAN (ACTIVE FILES ONLY)
            if hasattr(settings, 'MEDIA_ROOT') and os.path.exists(settings.MEDIA_ROOT):
                for rel_path in active_files:
                    # Hanapin yung file sa hard drive mo
                    abs_path = os.path.join(settings.MEDIA_ROOT, rel_path)
                    
                    # Siguraduhing nag-e-exist pa yung file bago i-zip para walang error
                    if os.path.exists(abs_path) and os.path.isfile(abs_path):
                        zip_path = os.path.join('media', rel_path)
                        zip_file.write(abs_path, zip_path)
                        
        # 4. I-download ang ginawang ZIP file sa user
        zip_file_obj = open(temp_zip_path, 'rb')
        return FileResponse(zip_file_obj, as_attachment=True, filename=filename)

    except Exception as e:
        return HttpResponse(f"Error during full backup: {str(e)}", status=500)

@staff_member_required
@login_required
def restore_system_backup_view(request):
    if request.method == 'POST':
        # Kunin yung in-upload na file
        uploaded_file = request.FILES.get('backup_zip')
        
        if not uploaded_file or not uploaded_file.name.endswith('.zip'):
            messages.error(request, "Mali ang file. Mangyaring mag-upload ng valid na .zip backup file.")
            return redirect('admin:index')

        try:
            # Gumawa ng temporary folder para i-extract ang zip
            temp_dir = tempfile.mkdtemp()
            
            # I-extract ang laman ng ZIP file
            with zipfile.ZipFile(uploaded_file, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # 1. RESTORE DATABASE
            json_path = os.path.join(temp_dir, 'database_backup.json')
            if os.path.exists(json_path):
                # Ang 'loaddata' ang nagbabalik ng data sa database base sa JSON file
                call_command('loaddata', json_path)
            else:
                messages.warning(request, "Walang nakitang 'database_backup.json' sa loob ng zip.")

            # 2. RESTORE MEDIA FILES
            extracted_media_dir = os.path.join(temp_dir, 'media')
            if os.path.exists(extracted_media_dir) and hasattr(settings, 'MEDIA_ROOT'):
                # Ikopya ang na-extract na media files papunta sa actual MEDIA_ROOT folder mo
                # Ang dirs_exist_ok=True ay para i-merge niya yung files nang walang error
                shutil.copytree(extracted_media_dir, settings.MEDIA_ROOT, dirs_exist_ok=True)
            
            # Linisin ang temporary folder para hindi makalat sa server
            shutil.rmtree(temp_dir)

            messages.success(request, "System successfully restored from backup!")
            
        except Exception as e:
            messages.error(request, f"Error during restore: {str(e)}")
            
        return redirect('admin:index')

    # Kung hindi POST request, ibalik lang sa admin dashboard
    return redirect('admin:index')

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
