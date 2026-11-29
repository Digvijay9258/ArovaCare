from django.conf import settings
from django.db import models


class DoctorProfile(models.Model):

    VERIFICATION_STATUS = [
        ("PENDING", "Pending"),
        ("VERIFIED", "Verified"),
        ("REJECTED", "Rejected"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="doctor_profile",
    )

    full_name = models.CharField(max_length=150)

    specialization = models.CharField(max_length=150)

    medical_registration_number = models.CharField(max_length=100, unique=True)

    qualification = models.CharField(max_length=200, blank=True)

    experience_years = models.PositiveIntegerField(default=0)

    hospital_or_clinic = models.CharField(max_length=200, blank=True)

    consultation_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    bio = models.TextField(blank=True)

    profile_photo = models.ImageField(
        upload_to="doctors/profile/", null=True, blank=True
    )

    verification_status = models.CharField(
        max_length=20, choices=VERIFICATION_STATUS, default="PENDING"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Dr. {self.full_name}"


class DoctorVerificationDocument(models.Model):

    DOCUMENT_TYPES = [
        ("MEDICAL_QUALIFICATION", "Medical Qualification"),
        ("MEDICAL_REGISTRATION", "Medical Registration"),
        ("IDENTITY", "Identity Verification"),
        ("SUPPORTING", "Supporting Document"),
    ]

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("VERIFIED", "Verified"),
        ("REJECTED", "Rejected"),
    ]

    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE,
        related_name="verification_documents",
    )

    document_type = models.CharField(
        max_length=40,
        choices=DOCUMENT_TYPES,
    )

    file = models.FileField(
        upload_to="doctors/verification/%Y/%m/",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING",
    )

    rejection_reason = models.TextField(
        blank=True,
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True,
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_doctor_documents",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.doctor.full_name} - " f"{self.get_document_type_display()}"
