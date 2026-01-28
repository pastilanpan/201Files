from django.contrib import admin
from django.utils.html import format_html
from .models import Employee, Department, EmployeeDocument

class AdminTheme(admin.ModelAdmin):
    class Media:
     css = {
         'all': ('admin/custom_admin.css',)
     }

class DocumentInline(admin.TabularInline):
    model = EmployeeDocument
    extra = 1 # Bilang ng empty rows para sa upload

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    # Anong columns ang makikita sa listahan
    list_display = ('show_photo', 'employee_id', 'full_name', 'department', 'position', 'employment_status')
    list_filter = ('employment_status', 'department', 'date_hired')
    search_fields = ('first_name', 'last_name', 'employee_id')
    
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