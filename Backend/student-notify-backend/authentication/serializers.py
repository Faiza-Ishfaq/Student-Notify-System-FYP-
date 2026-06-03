from rest_framework import serializers
from .models import User, RegisteredUser

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6, required=True)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ("id", "email", "username", "first_name", "last_name", "password", "role")

    def create(self, validated_data):
        password = validated_data.pop("password")
        # role is saved but user remains inactive until verify-role is done
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.is_active = False
        user.is_verified = False
        user.save()
        return user

class VerifyRoleSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES)
    university_email = serializers.EmailField()
    code = serializers.CharField()

    def validate(self, data):
        # user exists
        try:
            user = User.objects.get(id=data["user_id"])
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found.")
        data["user_obj"] = user

        # check role matches user's chosen role
        if user.role != data["role"]:
            raise serializers.ValidationError("Role mismatch with the signed-up role.")

        # RegisteredUser check
        try:
            reg = RegisteredUser.objects.get(university_email=data["university_email"], role=data["role"])
        except RegisteredUser.DoesNotExist:
            raise serializers.ValidationError("No registration record found for this university email and role.")
        if reg.is_used:
            raise serializers.ValidationError("This registration code has already been used.")
        if reg.code != data["code"]:
            raise serializers.ValidationError("Invalid verification code.")
        data["reg_obj"] = reg
        return data

class RegisteredUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegisteredUser
        fields = ("id", "university_email", "code", "role", "created_by", "is_used", "created_at")
        read_only_fields = ("created_by", "is_used", "created_at")
