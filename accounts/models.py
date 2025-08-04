from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import User


class Course(models.Model):
    title = models.CharField(max_length=200)
    instructor = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)

    def __str__(self):
        return self.title

#add teacher model
# accounts/models.py


from django.contrib.auth.models import User
from django.db import models

class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    subject = models.CharField(max_length=100)
    experience = models.PositiveIntegerField()

    def __str__(self):
        return self.full_name

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    Grade = models.CharField(max_length=50)  # Class/Grade
    roll_number = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.full_name


from django.db import models

# For content type choices
CONTENT_TYPE_CHOICES = [
    ('video', 'Video'),
    ('pdf', 'PDF Document'),
    ('ppt', 'Presentation'),
    ('quiz', 'Quiz'),
    ('assignment', 'Assignment'),
]

class Course1(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2,default=0.00)  # 💡 this field is causing the error
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.title

class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.module.title} - {self.title}"

class LessonContent(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='contents')
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='lesson_content/', blank=True, null=True)
    url = models.URLField(blank=True, null=True)  # For video links (YouTube, etc.)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.lesson.title} - {self.content_type}"
#fee structure
# models.py

from django.db import models

class Class(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class FeeStructure(models.Model):
    student_class = models.ForeignKey(Class, on_delete=models.CASCADE)
    tuition_fee = models.DecimalField(max_digits=10, decimal_places=2)
    admission_fee = models.DecimalField(max_digits=10, decimal_places=2)
    other_fee = models.DecimalField(max_digits=10, decimal_places=2)

    def total_fee(self):
        return self.tuition_fee + self.admission_fee + self.other_fee

    def __str__(self):
        return f"{self.student_class.name} Fee Structure"

#attendance----

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True, null=True)
    full_name = models.CharField(max_length=100, blank=True, null=True)
    subject = models.CharField(max_length=100, blank=True, null=True)
    experience = models.IntegerField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='added_teachers')

    def __str__(self):
        return self.full_name or self.user.username

class TeacherAttendance(models.Model):
    teacher = models.ForeignKey(TeacherProfile, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)

    def status(self):
        if self.check_in_time and not self.check_out_time:
            return "Checked In"
        elif self.check_out_time:
            return "Checked Out"
        return "Not Checked In"

    def __str__(self):
        return f"{self.teacher.user.username} - {self.date}"




