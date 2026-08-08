from rest_framework import viewsets
from .models import StudentProfile, Education, Preferences
from .serializers import StudentProfileSerializer, EducationSerializer, PreferencesSerializer


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related("user", "country", "nationality").all()
    serializer_class = StudentProfileSerializer
    filterset_fields = ["country", "nationality", "assigned_counselor"]
    search_fields = ["user__email", "user__first_name", "user__last_name"]


class EducationViewSet(viewsets.ModelViewSet):
    queryset = Education.objects.all()
    serializer_class = EducationSerializer
    filterset_fields = ["student", "degree_level", "country", "passout_year"]


class PreferencesViewSet(viewsets.ModelViewSet):
    queryset = Preferences.objects.all()
    serializer_class = PreferencesSerializer
    filterset_fields = ["student", "preferred_study_level"]
