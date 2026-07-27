from rest_framework import serializers
from .models import StudentProfile, Education, Preferences


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = "__all__"


class PreferencesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Preferences
        fields = "__all__"


class StudentProfileSerializer(serializers.ModelSerializer):
    education_history = EducationSerializer(many=True, read_only=True)
    preferences = PreferencesSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at", "profile_completion_percentage"]
