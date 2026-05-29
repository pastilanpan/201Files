import os
from pathlib import Path
from django.contrib import admin
from django.utils.html import format_html
from urllib3 import request
from .models import CompanyDocument, CompanyDocumentFile, Employee, Department, EmployeeDocument
# from django.contrib.auth.models import Group
from django import forms
from django.contrib import messages

# --- Export Imports ---
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from openpyxl import Workbook
from django.utils.safestring import mark_safe
from django.contrib.admin.widgets import AdminFileWidget
# ==========================================
# 1. CUSTOM WIDGET PARA SA MODAL POPUP (FIXED LAYOUT)
# ==========================================
class ModalImageWidget(AdminFileWidget): # <-- Pinalitan natin ito ng AdminFileWidget
    def render(self, name, value, attrs=None, renderer=None):
        # Kukunin nito yung standard na maayos na layout ng Django Admin
        output = super().render(name, value, attrs, renderer)
        
        # Kapag may photo
        if value and hasattr(value, 'url'):
            modal_script = f'''
            <script>
            document.addEventListener("DOMContentLoaded", function() {{
                let links = document.querySelectorAll('a[href="{value.url}"]');
                
                links.forEach(function(link) {{
                    link.onclick = function(e) {{
                        e.preventDefault(); 
                        
                        let modal = document.createElement("div");
                        modal.style.position = "fixed";
                        modal.style.top = "0"; modal.style.left = "0";
                        modal.style.width = "100%"; modal.style.height = "100%";
                        modal.style.backgroundColor = "rgba(0,0,0,0.85)";
                        modal.style.zIndex = "10000";
                        modal.style.display = "flex";
                        modal.style.justifyContent = "center";
                        modal.style.alignItems = "center";
                        modal.style.cursor = "pointer";

                        let closeBtn = document.createElement("span");
                        closeBtn.innerHTML = "&times;";
                        closeBtn.style.position = "absolute";
                        closeBtn.style.top = "20px";
                        closeBtn.style.right = "40px";
                        closeBtn.style.color = "white";
                        closeBtn.style.fontSize = "50px";
                        closeBtn.style.fontWeight = "bold";

                        let img = document.createElement("img");
                        img.src = "{value.url}";
                        img.style.maxWidth = "85%";
                        img.style.maxHeight = "85%";
                        img.style.borderRadius = "8px";
                        img.style.boxShadow = "0 8px 16px rgba(0,0,0,0.6)";

                        modal.appendChild(closeBtn);
                        modal.appendChild(img);
                        document.body.appendChild(modal);

                        modal.onclick = function() {{
                            document.body.removeChild(modal);
                        }};
                    }};
                }});
            }});
            </script>
            '''
            return mark_safe(output + modal_script)
            
        return output
    
class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={'multiple': True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class EmployeeAdminForm(forms.ModelForm):
    # This field is for the bulk selection
    multiple_upload = MultipleFileField(
        required=False, 
        #label="Multiple Document Upload Here", 
        help_text="Select multiple files to upload, prefer PDF file format."
    )

    class Meta:
        model = Employee
        fields = '__all__'
        widgets = {
            'photo': ModalImageWidget(), 
        }

# --- EXPORT ACTIONS (DESKTOP APP VERSION - SAVES TO DOWNLOADS) ---

def export_employees_excel(modeladmin, request, queryset):
    downloads_path = Path.home() / 'Downloads' / 'Employee_Summary_List.xlsx'
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"
    
    ws.append(['No.', 'Employee ID', 'Full Name', 'Unit', 'Position', 'Status', 'Date Hired', 'Salary'])
    
    for cell in ws[1]:
        cell.font = Font(bold=True)
        
    # GINAMIT ANG `enumerate` PARA MAGKAROON NG NUMBER 1, 2, 3...
    for index, obj in enumerate(queryset, start=1):
        ws.append([index, obj.employee_id, f"{obj.last_name}, {obj.first_name} {obj.middle_name} ", 
                   str(obj.department), obj.position, obj.employment_status, str(obj.date_hired), obj.salary])
                   
    for col in ws.columns:
        max_length = 0
        column = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[column].width = max_length + 5
        
    wb.save(downloads_path)
    messages.success(request, f"Success! Excel file saved directly to your Downloads : {downloads_path}")
        
export_employees_excel.short_description = "Export to Excel (Save to Downloads)"

# --- PDF Export (Saves to Downloads) ---
def export_employees_pdf(modeladmin, request, queryset):
    # 1. Kunin ang Downloads path ng computer ng user
    downloads_path = Path.home() / 'Downloads' / 'Employee_Summary_List.pdf'
    
    template_path = 'admin/employee_pdf_template.html'
    context = {'employees': queryset}
    template = get_template(template_path)
    html = template.render(context)
    
    # 2. I-SAVE NANG DIREKTA SA DOWNLOADS FOLDER NG PC
    with open(downloads_path, "wb") as pdf_file:
        pisa_status = pisa.CreatePDF(html, dest=pdf_file)
        
    if pisa_status.err:
        messages.error(request, 'Error to generating PDF.')
    else:
        messages.success(request, f"Success! PDF file saved directly to your Downloads : {downloads_path}")

export_employees_pdf.short_description = "Export to PDF (Save to Downloads)"

# --- ADMIN CLASSES ---

class DocumentInline(admin.TabularInline):
    model = EmployeeDocument
    extra = 0 
    readonly_fields = ('file_link','date_uploaded',)

    fields = ('document_name', 'file_link','date_uploaded')

 # --- ANG VIEW BUTTON (MODAL POPUP NA MAY X BUTTON) ---
    def file_link(self, obj):
        if obj.file and obj.pk:
            # 1. Kunin ang file extension (ex: '.jpg', '.pdf', '.png')
            ext = os.path.splitext(obj.file.name)[1].lower()
            
            # 2. I-check kung picture ba ito
            is_image = ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']

            # 3. Kung picture, <img> ang gagamitin. Kung hindi, <iframe> (para sa PDF)
            if is_image:
                # Ang "object-fit: contain" ang pipigil sa pag-stretch at scroll ng picture
                media_tag = '<img src="{1}" style="width: 100%; height: 100%; object-fit: contain;" />'
                # Tatanggalin natin ang white background para mas maganda tignan ang picture
                bg_color = 'transparent' 
                box_shadow = 'none'
            else:
                media_tag = '<iframe src="{1}" style="width: 100%; height: 100%; border: none;"></iframe>'
                bg_color = 'white'
                box_shadow = '0 8px 16px rgba(0,0,0,0.6)'

            # 4. I-return ang HTML
            return format_html(
                '''
                <!-- Yung View Button -->
                <a href="javascript:void(0);" 
                   onclick="document.getElementById('doc-modal-{0}').style.display='flex'" 
                   style="background-color:#417690; color:white; padding:6px 12px; margin-top: 12px; border-radius:4px; text-decoration:none; font-weight:bold; font-size: 13px;">
                   👁️ View
                </a>

                <!-- Yung Modal Popup -->
                <div id="doc-modal-{0}" 
                     style="display:none; position:fixed; z-index:10000; left:0; top:0; width:100%; height:100%; background-color:rgba(0,0,0,0.85); justify-content:center; align-items:center;">
                    
                    <!-- 'X' Close Button -->
                    <span onclick="document.getElementById('doc-modal-{0}').style.display='none'" 
                          style="position:absolute; top:20px; right:40px; color:white; font-size:50px; font-weight:bold; cursor:pointer; z-index:10001;"
                          title="Close">
                        &times;
                    </span>
                    
                    <!-- Container ng Document/Image -->
                    <div style="width: 100%; max-width: 800px; height: 85vh; background: {2}; border-radius: 8px; overflow: hidden; box-shadow: {3}; display: flex; justify-content: center; align-items: center;">
                        ''' + media_tag + '''
                    </div>
                </div>
                ''',
                obj.pk,         # {0} - ID ng row
                obj.file.url,   # {1} - URL ng file
                bg_color,       # {2} - Mapapalitan depende kung PDF o Picture
                box_shadow      # {3} - Mapapalitan depende kung PDF o Picture
            )
        return "No File"
    
    file_link.short_description = "View"

    # --- I-DISABLE ANG ADD BUTTON SA ILALIM (Dahil doon na sila sa taas mag-uupload) ---
    def has_add_permission(self, request, obj=None):
        return False
    
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    form = EmployeeAdminForm  # FIX 1: Link the custom form
    
    list_display = ('show_photo', 'employee_id', 'full_name', 'department', 'position', 'employment_status', 'salary')
    list_filter = ('employment_status', 'department', 'date_hired')
    search_fields = ('first_name', 'last_name', 'employee_id', 'department__name', 'employment_status', 'position', 'salary')
    actions = [export_employees_excel, export_employees_pdf]

    fieldsets = (
        ('Personal Identity', {
            'fields': ('photo', 'employee_id', ('first_name', 'middle_name', 'last_name'), ('birth_date', 'gender', 'civil_status'))
        }),
        ('Contact Information', {
            'fields': ('email', 'contact_number', 'address'),
        }),
        ('Job Details', {
            'fields': ('department', 'position', 'date_hired', 'employment_status', 'salary'),
        }),
        ('Multiple Document Upload', { # FIX 2: Add multiple_upload to the fieldsets
            'fields': ('multiple_upload',),
            'description': 'Select multiple files to upload.'
        }),
    )

    inlines = [DocumentInline]

    def save_model(self, request, obj, form, change):
        
        super().save_model(request, obj, form, change)
        
        files = request.FILES.getlist('multiple_upload')
        for f in files:
            EmployeeDocument.objects.create(
                employee=obj,
                file=f,
                document_name=f.name # Sets name to filename automatically
            )
       
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    def show_photo(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:50%;" />', obj.photo.url)
        return "No Photo"
    show_photo.short_description = 'Photo'

#---FORM FOR COMAPANY DOCUMENTS---
class CompanyDocumentAdminForm(forms.ModelForm):
    multiple_upload = MultipleFileField(
        required=False, 
        help_text="Select multiple files to upload prefer PDF file format."
    )

    class Meta:
        model = CompanyDocument 
        fields = '__all__'

# --- INLINE FOR VIEWING AND DELETING ONLY ---
class CompanyDocumentFileInline(admin.TabularInline):
    model = CompanyDocumentFile  
    extra = 0
    readonly_fields = ('clean_filename', 'file_link')
    fields = ('clean_filename', 'file_link')

    def clean_filename(self, obj):
        if obj.file:
            return os.path.basename(obj.file.name)
        return ""
    clean_filename.short_description = "File Name"

 # --- ANG VIEW BUTTON (MODAL POPUP NA MAY X BUTTON) ---
    def file_link(self, obj):
        if obj.file and obj.pk:
            # 1. Kunin ang file extension (ex: '.jpg', '.pdf', '.png')
            ext = os.path.splitext(obj.file.name)[1].lower()
            
            # 2. I-check kung picture ba ito
            is_image = ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']

            # 3. Kung picture, <img> ang gagamitin. Kung hindi, <iframe> (para sa PDF)
            if is_image:
                # Ang "object-fit: contain" ang pipigil sa pag-stretch at scroll ng picture
                media_tag = '<img src="{1}" style="width: 100%; height: 100%; object-fit: contain;" />'
                # Tatanggalin natin ang white background para mas maganda tignan ang picture
                bg_color = 'transparent' 
                box_shadow = 'none'
            else:
                media_tag = '<iframe src="{1}" style="width: 100%; height: 100%; border: none;"></iframe>'
                bg_color = 'white'
                box_shadow = '0 8px 16px rgba(0,0,0,0.6)'

            # 4. I-return ang HTML
            return format_html(
                '''
                <!-- Yung View Button -->
                <a href="javascript:void(0);" 
                   onclick="document.getElementById('doc-modal-{0}').style.display='flex'" 
                   style="background-color:#417690; color:white; padding:6px 12px; margin-top: 12px; border-radius:4px; text-decoration:none; font-weight:bold; font-size: 13px;">
                   👁️ View
                </a>

                <!-- Yung Modal Popup -->
                <div id="doc-modal-{0}" 
                     style="display:none; position:fixed; z-index:10000; left:0; top:0; width:100%; height:100%; background-color:rgba(0,0,0,0.85); justify-content:center; align-items:center;">
                    
                    <!-- 'X' Close Button -->
                    <span onclick="document.getElementById('doc-modal-{0}').style.display='none'" 
                          style="position:absolute; top:20px; right:40px; color:white; font-size:50px; font-weight:bold; cursor:pointer; z-index:10001;"
                          title="Close">
                        &times;
                    </span>
                    
                    <!-- Container ng Document/Image -->
                    <div style="width: 100%; max-width: 800px; height: 85vh; background: {2}; border-radius: 8px; overflow: hidden; box-shadow: {3}; display: flex; justify-content: center; align-items: center;">
                        ''' + media_tag + '''
                    </div>
                </div>
                ''',
                obj.pk,         # {0} - ID ng row
                obj.file.url,   # {1} - URL ng file
                bg_color,       # {2} - Mapapalitan depende kung PDF o Picture
                box_shadow      # {3} - Mapapalitan depende kung PDF o Picture
            )
        return "No File"
    
    file_link.short_description = "View"
    
    def has_add_permission(self, request, obj=None):
        return False

# --- ADMIN ---
@admin.register(CompanyDocument)
class CompanyDocumentAdmin(admin.ModelAdmin):
    form = CompanyDocumentAdminForm

    list_display = ('title', 'category', 'date_created')
    list_filter = ('category', 'date_created')
    search_fields = ('title', 'category')

    fieldsets = (
        (None, {
            'fields': ('title', 'category')
        }),
        ('Multiple File Upload', {
            'fields': ('multiple_upload',),
            'description': 'Select multiple files to upload, prefer PDF file format.'
        }),
    )

    inlines = [CompanyDocumentFileInline]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        
        files = request.FILES.getlist('multiple_upload')
        for f in files:
            CompanyDocumentFile.objects.create(
                company_document=obj,
                file=f
            )

# --- CLEANUP AND REGISTRATION ---
admin.site.register(Department )     
admin.site.site_url = None

# Safe unregister
# if admin.site.is_registered(Group):
#     admin.site.unregister(Group)