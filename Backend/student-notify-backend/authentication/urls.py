from django.urls import path
from . import views
from .views import AdminRegisterView, TeacherRegisterView, StudentRegisterView, VerifyRoleView, CreateInviteView

urlpatterns = [
    path("admin-register/", AdminRegisterView.as_view(), name="admin-register"),
    path("teacher-register/", TeacherRegisterView.as_view(), name="teacher-register"),
    path("student-register/", StudentRegisterView.as_view(), name="student-register"),
    path("verify-role/", VerifyRoleView.as_view(), name="verify-role"),
    path("create-invite/", CreateInviteView.as_view(), name="create-invite"),  # admin only
     path('test-mongo/', views.test_mongo, name='test-mongo'),
]
