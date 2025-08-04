
from django.contrib import admin

# Register your models here.
from .models import Course, TeacherProfile, StudentProfile,Course1, Module, Lesson, LessonContent
admin.site.register(Course) 
admin.site.register(TeacherProfile)
admin.site.register(StudentProfile)
admin.site.register(Course1)
admin.site.register(Module)
admin.site.register(Lesson)
admin.site.register(LessonContent)
from .models import FeeStructure
admin.site.register(FeeStructure)
