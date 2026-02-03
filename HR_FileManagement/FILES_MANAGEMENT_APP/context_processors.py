from django.contrib.auth.models import User
from .models import Employee, Department

def hr_dashboard_stats(request):
    if request.user.is_authenticated and request.user.is_staff: # Para sa admin only
        return {
            'total_employees': Employee.objects.count(),
            'active_employees': Employee.objects.filter(employment_status='Regular').count(),
            'total_departments': Department.objects.count(),
            # 'probationary_count': Employee.objects.filter(employment_status='Probationary').count(),
            'total_users': User.objects.count(),
        }
    return {}
 
    