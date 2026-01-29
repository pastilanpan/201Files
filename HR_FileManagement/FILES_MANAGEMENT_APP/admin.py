from django.contrib import admin
from django.utils.html import format_html
from .models import Employee, Department, EmployeeDocument

import csv
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from openpyxl import Workbook

# --- Export to Excel Function ---
# def export_employees_excel(modeladmin, request, queryset):
#     response = HttpResponse(content_type='application/ms-excel')
#     response['Content-Disposition'] = 'attachment; filename="Employee_Records.xlsx"'

#     wb = Workbook()
#     ws = wb.active
#     ws.title = "Employees"

#     # Header columns
#     columns = ['Employee ID', 'Full Name', 'Department', 'Position', 'Status', 'Date Hired']
#     ws.append(columns)

#     # Data rows
#     for obj in queryset:
#         ws.append([
#             obj.employee_id,
#             f"{obj.first_name} {obj.last_name}",
#             str(obj.department),
#             obj.position,
#             obj.employment_status,
#             obj.date_hired.strftime('%Y-%m-%d')
#         ])

#     wb.save(response)
#     return response

def export_employees_excel(modeladmin, request, queryset):
    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename="Employee_Records.xlsx"'

    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"

    # Header
    ws.append(['Employee ID', 'Full Name', 'Department', 'Position', 'Status', 'Date Hired'])
    for cell in ws[1]:
        cell.font = Font(bold=True)

    # Data
    for obj in queryset:
        ws.append([obj.employee_id, f"{obj.first_name} {obj.last_name}", str(obj.department), 
                   obj.position, obj.employment_status, str(obj.date_hired)])

    # Auto-fit columns
    for col in ws.columns:
        max_length = 0
        column = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[column].width = max_length + 5 # Extra 5 para maluwag talaga

    wb.save(response)
    return response

export_employees_excel.short_description = "Export Selected to Excel"

# --- Export to PDF Function ---
def export_employees_pdf(modeladmin, request, queryset):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="Employee_Summary.pdf"'
    
    # Gagawa tayo ng simpleng HTML structure para sa PDF
    template_path = 'admin/employee_pdf_template.html'
    context = {'employees': queryset}
    
    template = get_template(template_path)
    html = template.render(context)

    # Create PDF
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('May error sa pag-generate ng PDF', status=400)
    return response

export_employees_pdf.short_description = "Export Selected to PDF"

class AdminTheme(admin.ModelAdmin):
    class Media:
     css = {
         'all': ('admin/custom_admin.css',)
     }

class DocumentInline(admin.TabularInline):
    model = EmployeeDocument
    extra = 5 # Bilang ng empty rows para sa upload

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    # Anong columns ang makikita sa listahan
    list_display = ('show_photo', 'employee_id', 'full_name', 'department', 'position', 'employment_status')
    list_filter = ('employment_status', 'department', 'date_hired')
    search_fields = ('first_name', 'last_name', 'employee_id', 'department__name')
    actions = [export_employees_excel, export_employees_pdf]

    # Paano i-grupo ang mga input fields sa loob
    fieldsets = (
        ('Personal Identity', {
            'fields': ('photo', 'employee_id', ('first_name', 'middle_name', 'last_name'), ('birth_date', 'gender', 'civil_status'))
        }),
        ('Contact Information', {
            'fields': ('email', 'contact_number', 'address'),
        }),
        ('Job Details', {
            'fields': ('department', 'position', 'date_hired', 'employment_status'),
        }),
    )

    inlines = [DocumentInline]

    # Custom function para ipakita ang full name
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    # Custom function para ipakita ang picture sa listahan
    def show_photo(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="border-radius:50%;" />', obj.photo.url)
        return "No Photo"
    show_photo.short_description = 'Avatar'


admin.site.register(Department)     
admin.site.site_url = None