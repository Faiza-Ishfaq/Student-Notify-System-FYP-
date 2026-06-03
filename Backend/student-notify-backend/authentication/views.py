from django.http import JsonResponse
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .serializers import RegisterSerializer, VerifyRoleSerializer, RegisteredUserSerializer
from .models import RegisteredUser, User
from django.core.mail import send_mail
import secrets

# ===========================
# 🧪 Test MongoDB Connection View
# ===========================
def test_mongo(request):
    """
    GET /api/auth/test-mongo/
    Inserts a dummy user in MongoDB to verify connection
    """
    try:
        settings.db.users.insert_one({"name": "Alexa"})
        return JsonResponse({"message": "Inserted successfully ✅"})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# ===========================
# 👤 Admin Register View
# ===========================
class AdminRegisterView(APIView):
    def post(self, request):
        data = request.data.copy()
        data["role"] = "admin"
        serializer = RegisterSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {"message": "Admin signup created. Complete verification to activate.", "user_id": user.id},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===========================
# 👨‍🏫 Teacher Register View
# ===========================
class TeacherRegisterView(APIView):
    def post(self, request):
        data = request.data.copy()
        data["role"] = "teacher"
        serializer = RegisterSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {"message": "Teacher signup created. Complete verification to activate.", "user_id": user.id},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===========================
# 🧑‍🎓 Student Register View
# ===========================
class StudentRegisterView(APIView):
    def post(self, request):
        data = request.data.copy()
        data["role"] = "student"
        serializer = RegisterSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {"message": "Student signup created. Complete verification to activate.", "user_id": user.id},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===========================
# ✅ Verify Role View
# ===========================
class VerifyRoleView(APIView):
    """
    POST /api/auth/verify-role/
    body: { user_id, role, university_email, code }
    """
    def post(self, request):
        serializer = VerifyRoleSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data["user_obj"]
            reg = serializer.validated_data["reg_obj"]

            # assign university fields, mark active & verified
            user.uni_email = reg.university_email
            user.uni_code = reg.code
            user.is_active = True
            user.is_verified = True
            user.save()

            # mark registration used
            reg.is_used = True
            reg.save()

            return Response({"message": "Verification successful. You can now login."})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===========================
# ✉️ Admin — Create Invite & Send Email
# ===========================
class CreateInviteView(APIView):
    permission_classes = [permissions.IsAuthenticated]  # we'll check is_staff inside

    def post(self, request):
        # Only allow admin/staff to create invites
        if not request.user.is_staff and not request.user.is_superuser:
            return Response({"detail": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)

        data = request.data
        uni_email = data.get("university_email")
        role = data.get("role")

        if not uni_email or not role:
            return Response({"detail": "university_email and role required"}, status=status.HTTP_400_BAD_REQUEST)

        # generate a secure code
        code = secrets.token_hex(4).upper()  # example: 8 hex chars, you can change format

        reg, created = RegisteredUser.objects.get_or_create(
            university_email=uni_email,
            defaults={"role": role, "code": code, "created_by": request.user}
        )

        if not created:
            # if existing but not used, you can resend or return error
            if reg.is_used:
                return Response({"detail": "This university email has already been used."}, status=status.HTTP_400_BAD_REQUEST)
            # regenerate code and update
            reg.code = code
            reg.role = role
            reg.created_by = request.user
            reg.save()

        # send email to invited uni email (real SMTP required in settings)
        subject = "Student Notify System — Registration Code"
        message = (
            f"Hello,\n\nYou have been invited as a '{reg.role}' for Student Notify System.\n"
            f"Use this verification code to complete signup: {reg.code}\n\n"
            f"Visit the app and on the role verification page enter your university email and this code.\n\n"
            f"Regards,\nStudent Notify Team"
        )
        try:
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [reg.university_email], fail_silently=False)
        except Exception as e:
            # If sending fails, still return created reg but notify admin
            return Response(
                {"detail": "Invite created but sending email failed.", "error": str(e), "invite": RegisteredUserSerializer(reg).data},
                status=status.HTTP_201_CREATED
            )

        return Response({"detail": "Invite created and email sent.", "invite": RegisteredUserSerializer(reg).data}, status=status.HTTP_201_CREATED)
