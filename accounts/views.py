# views.py

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404

from .models import Course, TeacherProfile, StudentProfile
from .forms import (
    TeacherForm,
    TeacherEditForm,
    StudentForm,
    # StudentEditForm,
    CourseForm,
    ModuleForm,
    LessonForm,
    LessonContentForm,
)

# -------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------

def is_admin(user):
    return user.is_superuser or user.is_staff

def is_teacher(user):
    return hasattr(user, 'teacherprofile')

def is_student(user):
    return hasattr(user, 'studentprofile')

# -------------------------------------------------------------------
# Public / Auth Views
# -------------------------------------------------------------------

def homepage(request):
    courses = Course.objects.all()
    return render(request, 'homepage.html', {'courses': courses})

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email    = request.POST.get('email')
        password = request.POST.get('password')
        confirm  = request.POST.get('confirm_password')

        if password != confirm:
            messages.error(request, 'Passwords do not match')
            return render(request, 'register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return render(request, 'register.html')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, 'Account created successfully. Please login.')
        return redirect('login')

    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if not user:
            messages.error(request, 'Invalid username or password')
            return render(request, 'login.html')

        login(request, user)

        if is_admin(user):
            return redirect('admin_dashboard')
        elif is_teacher(user):
            return redirect('teacher_dashboard')
        elif is_student(user):
            return redirect('student_dashboard')
        else:
            messages.warning(request, "No specific role dashboard found. Redirected to homepage.")
            return redirect('homepage')

    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

# -------------------------------------------------------------------
# Admin Dashboard
# -------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    student_count = StudentProfile.objects.count()
    teacher_count = TeacherProfile.objects.count()
    course_count = Course.objects.count()

    classwise_counts = (
        StudentProfile.objects.values('Grade')
        .annotate(count=Count('id'))
        .order_by('Grade')
    )

    context = {
        'teacher_count': teacher_count,
        'student_count': student_count,
        'course_count': course_count,
        'classwise_counts': classwise_counts,
    }
    return render(request, 'admin_dashboard.html', context)

# -------------------------------------------------------------------
# Teacher CRUD (Admin only)
# -------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
@transaction.atomic
def add_teacher(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                user = User.objects.create_user(username=username, password=password)
                teacher_profile = form.save(commit=False)
                teacher_profile.user = user
                teacher_profile.save()

                messages.success(request, "Teacher added successfully.")
                return redirect('admin_dashboard')
    else:
        form = TeacherForm()

    return render(request, 'add_teacher.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def view_teachers(request):
    teachers = TeacherProfile.objects.select_related('user').all()
    return render(request, 'view_teachers.html', {'teachers': teachers})

@login_required
@user_passes_test(is_admin)
def edit_teacher(request, pk):
    teacher = get_object_or_404(TeacherProfile, pk=pk)

    if request.method == 'POST':
        form = TeacherEditForm(request.POST, instance=teacher)
        if form.is_valid():
            teacher = form.save(commit=False)

            teacher.user.username = form.cleaned_data['username']
            new_password = form.cleaned_data.get('new_password')
            if new_password:
                teacher.user.set_password(new_password)
                teacher.user.save()
                if request.user == teacher.user:
                    update_session_auth_hash(request, teacher.user)
            else:
                teacher.user.save()

            teacher.save()
            messages.success(request, "Teacher details updated successfully.")
            return redirect('view_teachers')
    else:
        form = TeacherEditForm(instance=teacher)

    return render(request, 'edit_teacher.html', {'form': form, 'teacher': teacher})

# -------------------------------------------------------------------
# Student CRUD (Admin only)
# -------------------------------------------------------------------

@login_required
@user_passes_test(is_admin)
@transaction.atomic
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                user = User.objects.create_user(username=username, password=password)
                student_profile = form.save(commit=False)
                student_profile.user = user
                student_profile.save()

                messages.success(request, "Student added successfully.")
                return redirect('admin_dashboard')
    else:
        form = StudentForm()

    return render(request, 'add_student.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def view_students(request):
    students = StudentProfile.objects.select_related('user').all()
    return render(request, 'view_students.html', {'students': students})

# -------------------------------------------------------------------
# Role Dashboards
# -------------------------------------------------------------------

@login_required
def teacher_dashboard(request):
    if not is_teacher(request.user):
        messages.error(request, "You are not authorized to view the teacher dashboard.")
        return redirect('homepage')
    return render(request, 'teacher_dashboard.html', {'user': request.user})

@login_required
def student_dashboard(request):
    if not is_student(request.user):
        messages.error(request, "You are not authorized to view the student dashboard.")
        return redirect('homepage')
    return render(request, 'student_dashboard.html', {'user': request.user})

# -------------------------------------------------------------------
# Course Views
# -------------------------------------------------------------------

@login_required
def course_list(request):
    courses = Course.objects.all()
    return render(request, 'course_list.html', {'courses': courses})

@login_required
@user_passes_test(is_admin)
def add_course(request):
    form = CourseForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('course_list')
    return render(request, 'add_course.html', {'form': form})

#fee structure
# views.py

# views.py

# views.py

from django.shortcuts import render, redirect, get_object_or_404
from .models import FeeStructure, Class
from .forms import FeeStructureForm

def manage_fee_structure(request):
    editing = False
    selected_class_id = request.GET.get('class_id')
    classes = Class.objects.all()

    if selected_class_id:
        fee_list = FeeStructure.objects.filter(student_class__id=selected_class_id)
    else:
        fee_list = FeeStructure.objects.all()

    if request.method == 'POST':
        form = FeeStructureForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('fee_structure_manage')
    else:
        form = FeeStructureForm()

    context = {
        'form': form,
        'fee_list': fee_list,
        'classes': classes,
        'selected_class_id': selected_class_id,
        'editing': editing,
    }
    return render(request, 'fee_structure_manage.html', context)


def edit_fee_structure(request, pk):
    fee = get_object_or_404(FeeStructure, pk=pk)
    editing = True
    classes = Class.objects.all()
    selected_class_id = request.GET.get('class_id')

    if request.method == 'POST':
        form = FeeStructureForm(request.POST, instance=fee)
        if form.is_valid():
            form.save()
            return redirect('fee_structure_manage')
    else:
        form = FeeStructureForm(instance=fee)

    fee_list = FeeStructure.objects.all()
    context = {
        'form': form,
        'editing': editing,
        'fee_list': fee_list,
        'classes': classes,
        'selected_class_id': selected_class_id,
    }
    return render(request, 'fee_structure_manage.html', context)
#attendance views
from django.shortcuts import render, redirect
from django.utils import timezone
from .models import TeacherProfile, TeacherAttendance
from django.contrib.auth.decorators import login_required


@login_required
def teacher_check_in(request):
    teacher = TeacherProfile.objects.get(user=request.user)
    today = timezone.now().date()

    attendance, created = TeacherAttendance.objects.get_or_create(teacher=teacher, date=today)

    if not attendance.check_in_time:
        attendance.check_in_time = timezone.now().time()
        attendance.save()
    return redirect('teacher_dashboard')

@login_required
def teacher_check_out(request):
    teacher = TeacherProfile.objects.get(user=request.user)
    today = timezone.now().date()

    try:
        attendance = TeacherAttendance.objects.get(teacher=teacher, date=today)
        if not attendance.check_out_time:
            attendance.check_out_time = timezone.now().time()
            attendance.save()
    except TeacherAttendance.DoesNotExist:
        pass

    return redirect('teacher_dashboard')

@login_required
def admin_view_attendance(request):
    today = timezone.now().date()
    records = TeacherAttendance.objects.filter(date=today).select_related('teacher__user')
    return render(request, 'admin_attendance_view.html', {'records': records})


@login_required
def teacher_attendance(request):
    teacher = TeacherProfile.objects.get(user=request.user)
    today = timezone.now().date()
    today_record = TeacherAttendance.objects.filter(teacher=teacher, date=today).first()
    return render(request, 'attendance.html', {'today_record': today_record}) 