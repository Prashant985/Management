from rest_framework import serializers
from .models import QuestionSet, Question, Option, Attempt, AttemptAnswer


class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ["id", "question", "text", "image","audio", "order", "is_correct"]
        extra_kwargs = {"is_correct": {"write_only": False}}


class OptionPublicSerializer(serializers.ModelSerializer):
    """Used when serving questions to a student taking the test — hides is_correct."""
    class Meta:
        model = Option
        fields = ["id", "text", "image","audio" ,"order"]


class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            "id", "question_set", "question_type", "text", "image", "audio",
            "explanation", "points", "order", "created_at", "options",
        ]


class QuestionPublicSerializer(serializers.ModelSerializer):
    """No `is_correct` leaked, no `explanation` until after answering."""
    options = OptionPublicSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "question_type", "text", "image", "audio", "points", "order", "options"]


class QuestionSetSerializer(serializers.ModelSerializer):
    question_count = serializers.ReadOnlyField()

    class Meta:
        model = QuestionSet
        fields = [
            "id", "title", "description", "category", "time_limit_minutes",
            "passing_score_percentage", "is_active", "created_by", "created_at",
            "updated_at", "question_count",
        ]
        read_only_fields = ["created_by", "created_at", "updated_at"]


class QuestionSetDetailSerializer(QuestionSetSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta(QuestionSetSerializer.Meta):
        fields = QuestionSetSerializer.Meta.fields + ["questions"]


class QuestionSetTakeSerializer(QuestionSetSerializer):
    """What a student sees when starting/taking a set — no answer keys."""
    questions = QuestionPublicSerializer(many=True, read_only=True)

    class Meta(QuestionSetSerializer.Meta):
        fields = QuestionSetSerializer.Meta.fields + ["questions"]


class AttemptAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttemptAnswer
        fields = ["id", "attempt", "question", "selected_option", "is_correct", "answered_at"]
        read_only_fields = ["is_correct", "answered_at"]


class AttemptSerializer(serializers.ModelSerializer):
    answers = AttemptAnswerSerializer(many=True, read_only=True)

    class Meta:
        model = Attempt
        fields = [
            "id", "student", "question_set", "status", "started_at", "submitted_at",
            "score", "max_score", "percentage", "passed", "answers",
        ]
        read_only_fields = ["started_at", "submitted_at", "score", "max_score", "percentage", "passed"]


class SubmitAnswerSerializer(serializers.Serializer):
    question = serializers.PrimaryKeyRelatedField(queryset=Question.objects.all())
    selected_option = serializers.PrimaryKeyRelatedField(queryset=Option.objects.all(), required=False, allow_null=True)
