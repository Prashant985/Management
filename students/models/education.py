from django.db import models


class Education(models.Model):
    class DegreeLevel(models.TextChoices):
        HIGH_SCHOOL = "high_school", "High School"
        DIPLOMA = "diploma", "Diploma"
        BACHELOR = "bachelor", "Bachelor"
        MASTER = "master", "Master"
        PHD = "phd", "PhD"

    student = models.ForeignKey("students.StudentProfile", on_delete=models.CASCADE, related_name="education_history")
    degree_level = models.CharField(max_length=32, choices=DegreeLevel.choices)
    institution_name = models.CharField(max_length=255)
    field_of_study = models.CharField(max_length=255, blank=True)
    country = models.ForeignKey("countries.Country", on_delete=models.SET_NULL, null=True, blank=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    grade = models.CharField(max_length=50, blank=True, help_text="GPA / Percentage / Grade")
    is_completed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-end_date"]

    def __str__(self):
        return f"{self.institution_name} ({self.degree_level})"
