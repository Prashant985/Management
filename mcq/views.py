from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.models import User
from accounts.permissions import IsCounselor
from students.models import StudentProfile

from .models import QuestionSet, Question, Option, Attempt, AttemptAnswer
from .serializers import (
    QuestionSetSerializer, QuestionSetDetailSerializer, QuestionSetTakeSerializer,
    QuestionSerializer, OptionSerializer, AttemptSerializer, SubmitAnswerSerializer,
)

def _is_staff_role(user):
    if not getattr(user, "is_authenticated", False):
        return False

    return (
        user.is_superuser
        or user.role in (
            User.Role.ADMIN,
            User.Role.COUNSELOR,
        )
    )


class QuestionSetViewSet(viewsets.ModelViewSet):
    """
    Admin/Counselor: full CRUD over question sets, including answer keys.
    Student: can list/retrieve active sets only, without answer keys
    (use the `take` action to fetch a clean version for attempting).
    """
    queryset = QuestionSet.objects.all()

    def get_serializer_class(self):
        if self.action == "retrieve":
            if (
                self.request
                and self.request.user.is_authenticated
                and _is_staff_role(self.request.user)
            ):
                return QuestionSetDetailSerializer
            return QuestionSetTakeSerializer

        return QuestionSetSerializer

    def get_queryset(self):
        qs = QuestionSet.objects.all()

        user = getattr(self.request, "user", None)

        if not user or not user.is_authenticated:
            return qs.none()

        if not _is_staff_role(user):
            qs = qs.filter(is_active=True)

        return qs

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsCounselor()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["get"])
    def take(self, request, pk=None):
        """Clean, answer-key-free view of a set — what a student sees when starting a test."""
        question_set = self.get_object()
        return Response(QuestionSetTakeSerializer(question_set).data)


class QuestionViewSet(viewsets.ModelViewSet):
    """Manage individual questions (with image/audio prompts) within a set."""
    queryset = Question.objects.select_related("question_set").prefetch_related("options")
    serializer_class = QuestionSerializer
    filterset_fields = ["question_set", "question_type"]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsCounselor()]
        return [permissions.IsAuthenticated()]


class OptionViewSet(viewsets.ModelViewSet):
    """Manage answer options (with optional images) for a question."""
    queryset = Option.objects.all()
    serializer_class = OptionSerializer
    filterset_fields = ["question", "is_correct"]
    permission_classes = [IsCounselor]


class AttemptViewSet(viewsets.ModelViewSet):
    """
    A student's attempt at a question set.
    Students only ever see/manage their own attempts; staff see all.
    """
    queryset = Attempt.objects.select_related("student__user", "question_set").prefetch_related("answers")
    serializer_class = AttemptSerializer
    filterset_fields = ["student", "question_set", "status", "passed"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if _is_staff_role(user):
            return qs
        return qs.filter(student__user=user)

    def perform_create(self, serializer):
        # Students always start attempts as themselves.
        user = self.request.user
        if not _is_staff_role(user):
            student_profile = StudentProfile.objects.get(user=user)
            serializer.save(student=student_profile)
        else:
            serializer.save()

    @action(detail=True, methods=["post"], url_path="answer")
    def submit_answer(self, request, pk=None):
        """Submit (or update) one answer within this in-progress attempt."""
        attempt = self.get_object()
        if attempt.status != Attempt.Status.IN_PROGRESS:
            return Response({"detail": "This attempt is no longer in progress."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = SubmitAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.validated_data["question"]
        selected_option = serializer.validated_data.get("selected_option")

        answer, _created = AttemptAnswer.objects.update_or_create(
            attempt=attempt, question=question, defaults={"selected_option": selected_option}
        )
        return Response(AttemptSerializer(attempt).data)

    @action(detail=True, methods=["post"], url_path="finish")
    def finish(self, request, pk=None):
        """Submit the attempt and calculate the final score."""
        attempt = self.get_object()
        attempt.status = Attempt.Status.SUBMITTED
        attempt.submitted_at = timezone.now()
        attempt.save(update_fields=["status", "submitted_at"])
        attempt.grade()
        return Response(AttemptSerializer(attempt).data)

# Create your views here.
