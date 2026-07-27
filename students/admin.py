from django.contrib import admin
from .models import StudentProfile, Education, Preferences


class EducationInline(admin.TabularInline):
    model = Education
    extra = 0


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "country", "nationality", "assigned_counselor", "profile_completion_percentage")
    search_fields = ("user__email",)
    inlines = [EducationInline]


admin.site.register(Preferences)
