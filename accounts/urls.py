from django.urls import path
from . import views
from .views import manage_fee_structure
urlpatterns = [
    # Public Pages
    path('', views.homepage, name='homepage'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboards
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('teacher-dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),

    # Teacher Management
    path('add-teacher/', views.add_teacher, name='add_teacher'),
    path('view-teachers/', views.view_teachers, name='view_teachers'),
    path('teachers/<int:pk>/edit/', views.edit_teacher, name='edit_teacher'),

    # Student Management
    path('add-student/', views.add_student, name='add_student'),
    path('view-students/', views.view_students, name='view_students'),

    # Course Management
    path('courses/', views.course_list, name='course_list'),
    path('courses/add/', views.add_course, name='add_course'),

    # (Modules, Lessons, etc. can go here later)
    #free structure
    
     path('dashboard/fee-structure/', manage_fee_structure, name='manage_fee_structure'),
    path('dashboard/fee-structure/<int:fee_id>/', manage_fee_structure, name='edit_fee_structure'),
    #attendance
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/attendance/', views.teacher_attendance, name='teacher_attendance'),  # ✅ This is important
    path('teacher/check-in/', views.teacher_check_in, name='teacher_check_in'),
    path('teacher/check-out/', views.teacher_check_out, name='teacher_check_out'),
    path('attendance/', views.admin_view_attendance, name='admin_attendance'),

    
    
    ]
