from rest_framework import serializers
from .models import (
    DoctorProfile,
    DoctorVerificationDocument,
)


class DoctorProfileSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = DoctorProfile

        fields = [
            "id",
            "email",
            "full_name",
            "specialization",
            "medical_registration_number",
            "qualification",
            "experience_years",
            "hospital_or_clinic",
            "consultation_fee",
            "bio",
            "profile_photo",
            "verification_status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "email",
            "verification_status",
            "created_at",
            "updated_at",
        ]


class DoctorVerificationSerializer(serializers.ModelSerializer):

    class Meta:
        model = DoctorProfile

        fields = [
            "verification_status",
        ]

        extra_kwargs = {"verification_status": {"required": True}}

    def validate_verification_status(self, value):

        if value not in ["VERIFIED", "REJECTED"]:
            raise serializers.ValidationError("Status must be VERIFIED or REJECTED.")

        return value


class DoctorVerificationDocumentSerializer(serializers.ModelSerializer):

    document_type_display = serializers.CharField(
        source="get_document_type_display",
        read_only=True,
    )

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    doctor_name = serializers.CharField(
        source="doctor.full_name",
        read_only=True,
    )

    doctor_email = serializers.EmailField(
        source="doctor.user.email",
        read_only=True,
    )

    reviewed_by_email = serializers.EmailField(
        source="reviewed_by.email",
        read_only=True,
    )

    class Meta:
        model = DoctorVerificationDocument

        fields = [
            "id",
            "doctor",
            "doctor_name",
            "doctor_email",
            "document_type",
            "document_type_display",
            "file",
            "status",
            "status_display",
            "rejection_reason",
            "submitted_at",
            "reviewed_at",
            "reviewed_by_email",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "doctor",
            "doctor_name",
            "doctor_email",
            "document_type_display",
            "status",
            "status_display",
            "rejection_reason",
            "submitted_at",
            "reviewed_at",
            "reviewed_by_email",
            "updated_at",
        ]

    def validate_file(self, value):
        allowed_extensions = {
            ".pdf",
            ".jpg",
            ".jpeg",
            ".png",
        }

        extension = ""

        if value.name and "." in value.name:
            extension = (
                "."
                + value.name.rsplit(
                    ".",
                    1,
                )[1].lower()
            )

        if extension not in allowed_extensions:
            raise serializers.ValidationError(
                "Only PDF, JPG, JPEG and PNG files are allowed."
            )

        max_size = 10 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError("File size must not exceed 10 MB.")

        return value


class DoctorVerificationDocumentReviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = DoctorVerificationDocument

        fields = [
            "status",
            "rejection_reason",
        ]

    def validate(self, attrs):

        status = attrs.get(
            "status",
            self.instance.status,
        )

        rejection_reason = attrs.get(
            "rejection_reason",
            "",
        ).strip()

        if status not in [
            "VERIFIED",
            "REJECTED",
        ]:
            raise serializers.ValidationError(
                {"status": ("Status must be VERIFIED or REJECTED.")}
            )

        if status == "REJECTED" and not rejection_reason:
            raise serializers.ValidationError(
                {"rejection_reason": ("Rejection reason is required.")}
            )

        if status == "VERIFIED":
            attrs["rejection_reason"] = ""

        return attrs
