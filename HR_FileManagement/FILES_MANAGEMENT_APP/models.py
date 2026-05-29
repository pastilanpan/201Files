from django.db import models
from encrypted_model_fields.fields import EncryptedCharField, EncryptedTextField, EncryptedDateField

# Create your models here.
class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name or "Department"

class Employee(models.Model):
    # Choices para sa Dropdown
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female')]
    STATUS_CHOICES = [
        ('Regular', 'Regular'),
        ('Casual', 'Casual'),
        ('Contractual', 'Contractual'),
        ('Resigned', 'Resigned'),
        ('Terminated', 'Terminated'),
    ]

    # --- Basic Information ---
    employee_id = models.CharField(max_length=20, null=False, blank=False, verbose_name="Employee ID")
    photo = models.ImageField(upload_to='photos/', null=True, blank=True, help_text="Upload a recent photo of the employee prefer 2x2 size.")
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    
    # --- Contact Info ---
    email = models.EmailField(unique=True, null=True, blank=True)
    contact_number = EncryptedCharField(max_length=20)
    address = EncryptedTextField()

    # --- Personal Info ---
    birth_date = EncryptedDateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    civil_status = EncryptedCharField(max_length=20, default="Single")

    # --- Employment Info ---
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    position = models.CharField(max_length=100)
    date_hired = models.DateField()
    employment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Probationary')
    salary = models.CharField(max_length=20, help_text="Input the employee's salary here. You can use formats like '50000', '50k', or '50,000'.", default="0")

    def __str__(self):
        return f"{self.last_name}, {self.first_name}".strip() or "Employee"
    
class EmployeeDocument(models.Model):
    """Dito i-uupload ang mga 201 files gaya ng Resume, NBI, etc."""
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='documents')
    document_name = models.CharField(max_length=100, null=True, blank=True, help_text="Input the name of the document here") # Halimbawa: "Birth Certificate"
    file = models.FileField(upload_to='201_files/', help_text="Upload the document file (PDF, DOCX, EXCEL, OR IMAGE) here")
    date_uploaded = models.DateTimeField(auto_now_add=True)
    def __str__(self):
            return self.document_name or "Document"
    class Meta:
            verbose_name = "Employee Document"
            verbose_name_plural = "Employee Documents"

class CompanyDocument(models.Model):
    
    "Parent model for company-wide documents that are not tied to a specific employee, such as HR policies, company announcements, etc."
    CATEGORY_CHOICES = [
        ('Policy', 'Policy'),
        ('Memo', 'Memo'),
        ('Form', 'Form'),
        ('Other', 'Other'),
    ]
    
    """Dito i-uupload ang mga company documents gaya ng HR Policies, etc."""
    title = models.CharField(max_length=250, null=True, blank=True, help_text="Input the title of the document here") # Halimbawa: "HR Policies"
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='Other')
    date_created = models.DateTimeField(auto_now_add=True)
    def __str__(self):
            return self.title or "Company Document"
    class Meta:
            verbose_name = "Company Document"
            verbose_name_plural = "Company Documents"

class CompanyDocumentFile(models.Model):
    """CHILD: Model para sa mga files na naka-attach sa CompanyDocument, since pwedeng multiple files per document."""
    company_document = models.ForeignKey(CompanyDocument, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to='company_documents/', help_text="Upload the document file (PDF, DOCX, EXCEL, OR IMAGE) here")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
            return self.file.name or "Company Document File"
    class Meta:
            verbose_name = "Company Document File"
            verbose_name_plural = "Company Document Files"