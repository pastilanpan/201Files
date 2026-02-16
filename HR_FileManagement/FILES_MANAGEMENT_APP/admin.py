# from django.contrib import admin
# from django.utils.html import format_html
# from .models import Employee, Unit, EmployeeDocument
# from django.contrib.auth.models import Group
# from openpyxl.utils import get_column_letter
# from openpyxl.styles import Font
# from django.http import HttpResponse
# from django.template.loader import get_template
# from xhtml2pdf import pisa
# from openpyxl import Workbook
# # --- Export to Excel Function ---
# def export_employees_excel(modeladmin, request, queryset):
#     response = HttpResponse(content_type='application/ms-excel')
#     response['Content-Disposition'] = 'attachment; filename="Employee_Records.xlsx"'

#     wb = Workbook()
#     ws = wb.active
#     ws.title = "Employees"

#     # Header
#     ws.append(['Employee ID', 'Full Name', 'Unit', 'Position', 'Status', 'Date Hired'])
#     for cell in ws[1]:
#         cell.font = Font(bold=True)

#     # Data
#     for obj in queryset:
#         ws.append([obj.employee_id, f"{obj.first_name} {obj.last_name}", str(obj.unit), 
#                    obj.position, obj.employment_status, str(obj.date_hired)])

#     # Auto-fit columns
#     for col in ws.columns:
#         max_length = 0
#         column = get_column_letter(col[0].column)
#         for cell in col:
#             if cell.value:
#                 max_length = max(max_length, len(str(cell.value)))
#         ws.column_dimensions[column].width = max_length + 5 # Extra 5 para maluwag talaga

#     wb.save(response)
#     return response

# export_employees_excel.short_description = "Export Selected to Excel"

# # --- Export to PDF Function ---
# def export_employees_pdf(modeladmin, request, queryset):
#     response = HttpResponse(content_type='application/pdf')
#     response['Content-Disposition'] = 'attachment; filename="Employee_Summary.pdf"'
    
#     # HTML structure para sa PDF
#     template_path = 'admin/employee_pdf_template.html'
#     context = {'employees': queryset}
    
#     template = get_template(template_path)
#     html = template.render(context)

#     # Create PDF
#     pisa_status = pisa.CreatePDF(html, dest=response)
    
#     if pisa_status.err:
#         return HttpResponse('May error sa pag-generate ng PDF', status=400)
#     return response

# export_employees_pdf.short_description = "Export Selected to PDF"

# class AdminTheme(admin.ModelAdmin):
#     class Media:
#      css = {
#          'all': ('admin/custom_admin.css',)
#      }

# class DocumentInline(admin.TabularInline):
#     model = EmployeeDocument
#     extra = 5 # Bilang ng empty rows para sa upload

# @admin.register(Employee)
# class EmployeeAdmin(admin.ModelAdmin):
#     # Anong columns ang makikita sa listahan
#     list_display = ('show_photo', 'employee_id', 'full_name', 'unit', 'position', 'employment_status')
#     list_filter = ('employment_status', 'unit', 'date_hired')
#     search_fields = ('first_name', 'last_name', 'employee_id', 'unit__name', 'employment_status', 'position')
#     actions = [export_employees_excel, export_employees_pdf]

#     # Paano i-grupo ang mga input fields sa loob
#     fieldsets = (
#         ('Personal Identity', {
#             'fields': ('photo', 'employee_id', ('first_name', 'middle_name', 'last_name'), ('birth_date', 'gender', 'civil_status'))
#         }),
#         ('Contact Information', {
#             'fields': ('email', 'contact_number', 'address'),
#         }),
#         ('Job Details', {
#             'fields': ('unit', 'position', 'date_hired', 'employment_status'),
#         }),
#     )

#     inlines = [DocumentInline]

#     # Custom function para ipakita ang full name
#     def full_name(self, obj):
#         return f"{obj.first_name} {obj.last_name}"

#     # Custom function para ipakita ang picture sa listahan
#     def show_photo(self, obj):
#         if obj.photo:
#             return format_html('<img src="{}" width="50" height="50" style="border-radius:50%;" />', obj.photo.url)
#         return "No Photo"
#     show_photo.short_description = 'Photo'


# admin.site.register(Unit)     
# admin.site.site_url = None
# admin.site.unregister(Group)

from django.contrib import admin
from django.utils.html import format_html
from urllib3 import request
from .models import Employee, Unit, EmployeeDocument
from django.contrib.auth.models import Group
from django import forms

# --- Export Imports ---
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from openpyxl import Workbook
from cryptography.fernet import Fernet
from django.conf import settings
from django.core.files.base import ContentFile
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
        help_text="Select multiple files to upload them all at once."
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
    extra = 1 # Bilang ng empty rows para sa upload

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
            'description': 'Select multiple files to upload automatically as Employee Documents.'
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

# --- CLEANUP AND REGISTRATION ---
admin.site.register(Unit)     
admin.site.site_url = None

# Safe unregister
if admin.site.is_registered(Group):
    admin.site.unregister(Group)