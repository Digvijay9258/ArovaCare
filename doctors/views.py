from django.db.models import Q
from django.utils import timezone

from rest_framework import generics
from rest_framework.parsers import (
    FormParser,
    MultiPartParser,
)

from users.permissions import IsDoctor
from users.models import User

from .models import (
    DoctorProfile,
    DoctorVerificationDocument,
)
from .serializers import (
    DoctorProfileSerializer,
    DoctorVerificationSerializer,
    DoctorVerificationDocumentSerializer,
    DoctorVerificationDocumentReviewSerializer,
)
from .permissions import IsAdminUserRole


class DoctorProfileView(generics.RetrieveUpdateAPIView):

    serializer_class = DoctorProfileSerializer
    permission_classes = [IsDoctor]

    def get_object(self):

        profile, created = DoctorProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                "full_name": self.request.user.email,
                "specialization": "General Medicine",
                "medical_registration_number": (f"PENDING-{self.request.user.id}"),
            },
        )

        return profile


class DoctorVerificationView(generics.UpdateAPIView):

    queryset = DoctorProfile.objects.all()

    serializer_class = DoctorVerificationSerializer

    permission_classes = [IsAdminUserRole]

    http_method_names = ["patch"]


class DoctorListView(generics.ListAPIView):

    serializer_class = DoctorProfileSerializer

    def get_queryset(self):

        queryset = DoctorProfile.objects.filter(
            verification_status="VERIFIED"
        ).select_related("user")

        search = self.request.query_params.get("search")

        if search:
            queryset = queryset.filter(
                Q(full_name__icontains=search)
                | Q(specialization__icontains=search)
                | Q(hospital_or_clinic__icontains=search)
            )

        return queryset.order_by("full_name")


class DoctorVerificationDocumentListCreateView(generics.ListCreateAPIView):

    serializer_class = DoctorVerificationDocumentSerializer

    permission_classes = [IsDoctor]

    parser_classes = [
        MultiPartParser,
        FormParser,
    ]

    def get_queryset(self):

        profile = DoctorProfile.objects.filter(user=self.request.user).first()

        if not profile:
            return DoctorVerificationDocument.objects.none()

        return DoctorVerificationDocument.objects.filter(doctor=profile).order_by(
            "-submitted_at"
        )

    def perform_create(self, serializer):

        profile, created = DoctorProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                "full_name": self.request.user.email,
                "specialization": "General Medicine",
                "medical_registration_number": (f"PENDING-{self.request.user.id}"),
            },
        )

        serializer.save(
            doctor=profile,
            status="PENDING",
        )


class DoctorVerificationDocumentDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = DoctorVerificationDocumentSerializer

    permission_classes = [IsDoctor]

    parser_classes = [
        MultiPartParser,
        FormParser,
    ]

    http_method_names = [
        "get",
        "patch",
    ]

    def get_queryset(self):

        profile = DoctorProfile.objects.filter(user=self.request.user).first()

        if not profile:
            return DoctorVerificationDocument.objects.none()

        return DoctorVerificationDocument.objects.filter(doctor=profile)

    def perform_update(self, serializer):

        instance = self.get_object()

        if instance.status != "REJECTED":
            from rest_framework.exceptions import (
                ValidationError,
            )

            raise ValidationError(
                {"detail": ("Only rejected documents can be resubmitted.")}
            )

        serializer.save(
            status="PENDING",
            rejection_reason="",
            reviewed_at=None,
            reviewed_by=None,
        )


class AdminDoctorVerificationDocumentListView(generics.ListAPIView):

    serializer_class = DoctorVerificationDocumentSerializer

    permission_classes = [IsAdminUserRole]

    def get_queryset(self):

        queryset = DoctorVerificationDocument.objects.select_related(
            "doctor",
            "doctor__user",
            "reviewed_by",
        )

        status = self.request.query_params.get("status")

        if status:
            queryset = queryset.filter(status=status.upper())

        search = self.request.query_params.get("search")

        if search:
            queryset = queryset.filter(
                Q(doctor__full_name__icontains=search)
                | Q(doctor__user__email__icontains=search)
            )

        return queryset.order_by("-submitted_at")


class AdminDoctorVerificationDocumentReviewView(generics.UpdateAPIView):

    queryset = DoctorVerificationDocument.objects.select_related("doctor")

    serializer_class = DoctorVerificationDocumentReviewSerializer

    permission_classes = [IsAdminUserRole]

    http_method_names = ["patch"]

    def perform_update(self, serializer):

        document = serializer.save(
            reviewed_by=self.request.user,
            reviewed_at=timezone.now(),
        )

        self.update_doctor_verification_status(document.doctor)

    def update_doctor_verification_status(
        self,
        doctor,
    ):

        required_types = {
            "MEDICAL_QUALIFICATION",
            "MEDICAL_REGISTRATION",
            "IDENTITY",
        }

        documents = DoctorVerificationDocument.objects.filter(doctor=doctor)

        rejected_exists = documents.filter(status="REJECTED").exists()

        if rejected_exists:
            doctor.verification_status = "REJECTED"

        else:
            verified_required = set(
                documents.filter(
                    document_type__in=required_types,
                    status="VERIFIED",
                ).values_list(
                    "document_type",
                    flat=True,
                )
            )

            if required_types.issubset(verified_required):
                doctor.verification_status = "VERIFIED"

            else:
                doctor.verification_status = "PENDING"

        doctor.save(
            update_fields=[
                "verification_status",
                "updated_at",
            ]
        )
