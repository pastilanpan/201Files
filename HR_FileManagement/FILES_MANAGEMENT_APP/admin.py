import os
from django.contrib import admin
from django.utils.html import format_html
from urllib3 import request
from .models import CompanyDocument, CompanyDocumentFile, Employee, Unit, EmployeeDocument
# from django.contrib.auth.models import Group
from django import forms

# --- Export Imports ---
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from openpyxl import Workbook
# --- MULTIPLE FILE UPLOAD COMPONENTS ---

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

# --- EXPORT ACTIONS ---

def export_employees_excel(modeladmin, request, queryset):
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="Employee_Records.xlsx"'
    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"
    ws.append(['Employee ID', 'Full Name', 'Unit', 'Position', 'Status', 'Date Hired'])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for obj in queryset:
        ws.append([obj.employee_id, f"{obj.first_name} {obj.middle_name} {obj.last_name}", str(obj.unit), 
                   obj.position, obj.employment_status, str(obj.date_hired)])
    for col in ws.columns:
        max_length = 0
        column = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[column].width = max_length + 5
    wb.save(response)
    return response
export_employees_excel.short_description = "Export Selected to Excel"

def export_employees_pdf(modeladmin, request, queryset):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Employee_Summary.pdf"'
    template_path = 'admin/employee_pdf_template.html'
    context = {'employees': queryset}
    template = get_template(template_path)
    html = template.render(context)
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('May error sa pag-generate ng PDF', status=400)
    return response
export_employees_pdf.short_description = "Export Selected to PDF"

# --- ADMIN CLASSES ---

class DocumentInline(admin.TabularInline):
    model = EmployeeDocument
    extra = 0 # Bilang ng empty rows para sa upload
    readonly_fields = ('file_link','date_uploaded',)

    fields = ('document_name', 'file_link','date_uploaded')

     # --- KUKUNIN LANG ANG PANGALAN NG FILE (Walang 'Currently:') ---
    def clean_filename(self, obj):
        if obj.file:
            return os.path.basename(obj.file.name)
        return "Walang File"
    clean_filename.short_description = "File Name"

    # --- ANG VIEW BUTTON ---
    def file_link(self, obj):
        if obj.file:
            return format_html(
                '<a href="{}" target="_blank" style="background-color:#417690; color:white; padding:6px 12px; margin-top: 12px; border-radius:4px; text-decoration:none; font-weight:bold; font-size: 13px;">👁️ View</a>', 
                obj.file.url
            )
        return "No File"
    file_link.short_description = "View"

    # --- I-DISABLE ANG ADD BUTTON SA ILALIM (Dahil doon na sila sa taas mag-uupload) ---
    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    form = EmployeeAdminForm  # FIX 1: Link the custom form
    
    list_display = ('show_photo', 'employee_id', 'full_name', 'unit', 'position', 'employment_status')
    list_filter = ('employment_status', 'unit', 'date_hired')
    search_fields = ('first_name', 'last_name', 'employee_id', 'unit__name', 'employment_status', 'position')
    actions = [export_employees_excel, export_employees_pdf]

    fieldsets = (
        ('Personal Identity', {
            'fields': ('photo', 'employee_id', ('first_name', 'middle_name', 'last_name'), ('birth_date', 'gender', 'civil_status'))
        }),
        ('Contact Information', {
            'fields': ('email', 'contact_number', 'address'),
        }),
        ('Job Details', {
            'fields': ('unit', 'position', 'date_hired', 'employment_status'),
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
        model = EmployeeDocument
        fields = '__all__'

#--INLINE UPLOAD FOR VIEWING AND UPLOADING COMPANY DOCUMENTS IN THE ADMIN PANEL--

class CompanyDocumentFileInline(admin.TabularInline):
    model = CompanyDocumentFile  # (Siguraduhing tama ang pangalan ng model)
    extra = 0
    
    # 1. Idinagdag natin ang 'clean_filename' at inalis ang mismong 'file'
    readonly_fields = ('clean_filename', 'file_link', 'date_uploaded')
    fields = ('clean_filename', 'file_link', 'date_uploaded')

    # --- MALINIS NA FILE NAME (Tatanggalin ang 'company_documents/' directory) ---
    def clean_filename(self, obj):
        if obj.file:
            # Ito ay kukunin lang ang "memo.pdf" mula sa "company_documents/memo.pdf"
            return os.path.basename(obj.file.name)
        return "-"
    clean_filename.short_description = "File Name"

    # --- YUNG CUSTOM VIEW BUTTON MO ---
    def file_link(self, obj):
        if obj.file:
            return format_html(
                '<a href="{}" target="_blank" style="background-color:#417690; color:white; padding:6px 12px; border-radius:4px; text-decoration:none; font-weight:bold; font-size: 13px;">👁️ View File</a>', 
                obj.file.url
            )
        return "Walang File"
    file_link.short_description = "Action"

    # --- I-DISABLE ANG PAG-ADD DITO (Dahil doon na sila sa Multiple Upload nag-a-add) ---
    def has_add_permission(self, request, obj=None):
        return False


class CompanyDocumentFileInline(admin.TabularInline):
    model = CompanyDocumentFile  # (Siguraduhing tama ang pangalan)
    extra = 0
    
    # ITO ANG MAGPAPALINIS NG ITSURA (Tatanggalin ang default 'file' widget)
    readonly_fields = ('clean_filename', 'file_link')
    fields = ('clean_filename', 'file_link')

    def clean_filename(self, obj):
        # Tatanggalin nito ang "company_documents/" at ipapakita lang ang "Application_Letter.pdf"
        if obj.file:
            return os.path.basename(obj.file.name)
        return "Walang File"
    clean_filename.short_description = "File Name"

    def file_link(self, obj):
        if obj.file:
            return format_html(
                '<a href="{}" target="_blank" style="background-color:#417690; color:white; padding:5px 10px; border-radius:3px; text-decoration:none;">👁️ View</a>', 
                obj.file.url
            )
        return ""
    file_link.short_description = "VIEW"

    # I-disable natin ang pag-add sa ilalim dahil doon na sila sa taas mag-uupload
    def has_add_permission(self, request, obj=None):
        return False    
# class CompanyDocumentFileInline(admin.TabularInline):
#     model = CompanyDocumentFile
#     extra = 0
#     readonly_fields = ('file_link', 'uploaded_at',)
    

#      # ITO ANG GAGAWA NG CLICKABLE LINK
#     def file_link(self, obj):
#         if obj.file: # Kung may laman yung file
#             return format_html(
#                 '<a href="{}" target="_blank" style="background-color:#417690; margin-top:12px; color:white; padding:5px 10px; border-radius:3px; text-decoration:none;">View</a>', 
#                 obj.file.url
#             )
#         return "No file upload"
    
#     file_link.short_description = "Action" # Ito ang lalabas na title sa column

#--ADMIN MODEL---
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
admin.site.register(Unit)     
admin.site.site_url = None

# Safe unregister
# if admin.site.is_registered(Group):
#     admin.site.unregister(Group)