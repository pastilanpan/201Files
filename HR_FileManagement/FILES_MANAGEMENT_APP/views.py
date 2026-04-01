import os
from django.conf import settings
from django.http import HttpResponse, Http404
from django.contrib.admin.views.decorators import staff_member_required
import mimetypes
from django.http import HttpResponse, Http404
from django.contrib.auth.decorators import login_required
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
        filename = f"201Files_Backup_{date_str}.zip"
        
        # ========================================================
        # [FIX FOR .EXE] 
        # Hanapin ang 'Downloads' folder ng PC imbes na temp folder
        # ========================================================
        downloads_folder = os.path.join(os.path.expanduser('~'), 'Downloads')
        
        # Siguraduhing nage-exist ang Downloads folder (Safety Check)
        os.makedirs(downloads_folder, exist_ok=True)
        
        # Dito natin ise-save ang ZIP nang direkta
        save_zip_path = os.path.join(downloads_folder, filename)

        with zipfile.ZipFile(save_zip_path, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            
            # 1. DATABASE BACKUP (Human Readable JSON)
            db_out = io.StringIO()
            call_command('dumpdata', exclude=['contenttypes', 'auth.Permission', 'admin.logentry', 'sessions'], indent=4, stdout=db_out)
            zip_file.writestr('database_backup.json', db_out.getvalue())
            
            # 2. HANAPIN LAHAT NG ACTIVE MEDIA FILES SA DATABASE
            active_files = set()
            for model in apps.get_models():
                file_fields = [f.name for f in model._meta.fields if isinstance(f, FileField)]
                if file_fields:
                    for field_name in file_fields:
                        file_paths = model.objects.exclude(**{field_name: ''}).exclude(**{f"{field_name}__isnull": True}).values_list(field_name, flat=True)
                        for path in file_paths:
                            if path:
                                active_files.add(str(path))
            
            # 3. I-ZIP LANG ANG MGA FILES NA NASA LISTAHAN
            if hasattr(settings, 'MEDIA_ROOT') and os.path.exists(settings.MEDIA_ROOT):
                for rel_path in active_files:
                    abs_path = os.path.join(settings.MEDIA_ROOT, rel_path)
                    if os.path.exists(abs_path) and os.path.isfile(abs_path):
                        zip_path = os.path.join('media', rel_path)
                        zip_file.write(abs_path, zip_path)
                        
        # ========================================================
        # [FIX FOR .EXE] 
        # Magpadala ng message at i-redirect sa current page
        # Imbes na FileResponse na humihingi ng Browser Download
        # ========================================================
        messages.success(request, f"✅ Backup successfully saved! Please check your computer's 'Downloads' folder. File: {filename}")
        return redirect(request.META.get('HTTP_REFERER', 'admin:index'))

    except Exception as e:
        messages.error(request, f"❌ Error during full backup: {str(e)}")
        return redirect(request.META.get('HTTP_REFERER', 'admin:index'))


@staff_member_required
@login_required
def restore_system_backup_view(request):
    if request.method == 'POST':
        uploaded_file = request.FILES.get('backup_zip')
        
        if not uploaded_file or not uploaded_file.name.endswith('.zip'):
            messages.error(request, "❌ Invalid file. Please upload a valid .zip backup file.")
            return redirect(request.META.get('HTTP_REFERER', 'admin:index'))

        try:
            temp_dir = tempfile.mkdtemp()
            
            # I-extract ang laman ng ZIP file
            with zipfile.ZipFile(uploaded_file, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # 1. RESTORE DATABASE
            json_path = os.path.join(temp_dir, 'database_backup.json')
            if os.path.exists(json_path):
                # Ang 'loaddata' ang magbabasa ng JSON para i-restore ang records
                call_command('loaddata', json_path)
            else:
                messages.warning(request, "⚠️ No 'database_backup.json' found inside the zip. Only media files were restored.")

            # 2. RESTORE MEDIA FILES
            extracted_media_dir = os.path.join(temp_dir, 'media')
            if os.path.exists(extracted_media_dir) and hasattr(settings, 'MEDIA_ROOT'):
                # Siguraduhing nage-exist ang MEDIA_ROOT folder
                os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
                # I-merge ang mga files
                shutil.copytree(extracted_media_dir, settings.MEDIA_ROOT, dirs_exist_ok=True)
            
            # Linisin ang temporary folder
            shutil.rmtree(temp_dir)

            messages.success(request, "✅ System successfully restored from backup! The database and files have been updated.")
            
        except Exception as e:
            messages.error(request, f"❌ Error during restore: {str(e)}")
            
        # Manatili sa page kung nasaan ang backup/restore buttons
        return redirect(request.META.get('HTTP_REFERER', 'admin:index'))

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
