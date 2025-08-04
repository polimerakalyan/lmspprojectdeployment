# # forms.py
# from django import forms
# from .models import TeacherProfile

# class TeacherForm(forms.ModelForm):
#     username = forms.CharField(max_length=150, required=True)
#     password = forms.CharField(widget=forms.PasswordInput, required=True)

#     class Meta:
#         model = TeacherProfile
#         fields = ['full_name', 'phone', 'subject', 'experience']



from django import forms
from django.contrib.auth.models import User
from .models import TeacherProfile

class TeacherForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)

    class Meta:
        model = TeacherProfile
        fields = ['full_name', 'phone', 'subject', 'experience']


class TeacherEditForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True)
    new_password = forms.CharField(
        widget=forms.PasswordInput,
        required=False,
        help_text="Leave blank to keep the current password."
    )

    class Meta:
        model = TeacherProfile
        fields = ['full_name', 'phone', 'subject', 'experience']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['username'].initial = self.instance.user.username

    def clean_username(self):
        username = self.cleaned_data['username']
        user_qs = User.objects.filter(username=username)
        if self.instance and self.instance.pk:
            user_qs = user_qs.exclude(pk=self.instance.user.pk)
        if user_qs.exists():
            raise forms.ValidationError("This username is already taken.")
        return username
###student forms.py
from .models import StudentProfile

class StudentForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)

    class Meta:
        model = StudentProfile
        fields = ['full_name', 'phone', 'Grade', 'roll_number']

####-- lesson
from django import forms
from .models import Course, Module, Lesson, LessonContent

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'price']


class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ['course', 'title', 'order']

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['module', 'title', 'order']

class LessonContentForm(forms.ModelForm):
    class Meta:
        model = LessonContent
        fields = ['lesson', 'content_type', 'title', 'file', 'url', 'description']
# forms.py

from django import forms
from .models import FeeStructure

class FeeStructureForm(forms.ModelForm):
    class Meta:
        model = FeeStructure
        fields = ['student_class', 'tuition_fee', 'admission_fee', 'other_fee']
