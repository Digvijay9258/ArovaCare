from django.urls import path

from .views import (
    DoctorProfileView,
    DoctorVerificationView,
    DoctorListView,
    DoctorVerificationDocumentListCreateView,
    DoctorVerificationDocumentDetailView,
    AdminDoctorVerificationDocumentListView,
    AdminDoctorVerificationDocumentReviewView,
)

urlpatterns = [
    path(
        "",
        DoctorListView.as_view(),
        name="doctor-list",
    ),
    path(
        "profile/",
        DoctorProfileView.as_view(),
        name="doctor-profile",
    ),
    path(
        "<int:pk>/verify/",
        DoctorVerificationView.as_view(),
        name="doctor-verify",
    ),
    # Doctor verification documents
    path(
        "verification-documents/",
        DoctorVerificationDocumentListCreateView.as_view(),
        name="doctor-verification-documents",
    ),
    path(
        "verification-documents/<int:pk>/",
        DoctorVerificationDocumentDetailView.as_view(),
        name="doctor-verification-document-detail",
    ),
    # Admin verification queue
    path(
        "admin/verification-documents/",
        AdminDoctorVerificationDocumentListView.as_view(),
        name="admin-verification-documents",
    ),
    path(
        "admin/verification-documents/<int:pk>/review/",
        AdminDoctorVerificationDocumentReviewView.as_view(),
        name="admin-verification-document-review",
    ),
]
