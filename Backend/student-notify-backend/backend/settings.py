# ==========================================
# Django Settings for Student Notify System
# ==========================================

import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import timedelta
import smtplib
import inspect
import pymongo  # ✅ Native MongoDB connection

# ===========================
# Load Environment Variables
# ===========================
load_dotenv()

# ===========================
# Base Directory
# ===========================
BASE_DIR = Path(__file__).resolve().parent.parent

# ===========================
# Security Settings
# ===========================
SECRET_KEY = os.getenv("SECRET_KEY")
DEBUG = True
ALLOWED_HOSTS = ["*"]  # Development ke liye all hosts allowed

# ===========================
# Installed Apps
# ===========================
INSTALLED_APPS = [
    # Django Default Apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party Apps
    'rest_framework',
    'corsheaders',

    # Custom Apps
    'authentication',  # User model, signup/login, roles
]

# ===========================
# Custom User Model
# ===========================
AUTH_USER_MODEL = 'authentication.User'

# ===========================
# Middleware
# ===========================
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # CORS Middleware must be above CommonMiddleware
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ===========================
# URL Configuration
# ===========================
ROOT_URLCONF = 'backend.urls'

# ===========================
# Templates
# ===========================
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ===========================
# WSGI
# ===========================
WSGI_APPLICATION = 'backend.wsgi.application'

# ===========================
# 🟢 MongoDB Native Connection (pymongo)
# ===========================
MONGO_HOST = os.getenv('MONGO_HOST', "mongodb://127.0.0.1:27017")
MONGO_NAME = os.getenv('MONGO_NAME', "student_notify_db")

mongo_client = pymongo.MongoClient(MONGO_HOST)
db = mongo_client[MONGO_NAME]

# ✅ Example Usage:
# from django.http import JsonResponse
# from backend.settings import db
# def test_mongo(request):
#     db.users.insert_one({"name": "Faiza"})
#     return JsonResponse({"message": "Inserted successfully"})

# ===========================
# Django REST Framework + JWT
# ===========================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# ===========================
# Email Configuration (SMTP)
# ===========================
EMAIL_BACKEND = os.getenv('EMAIL_BACKEND')
EMAIL_HOST = os.getenv('EMAIL_HOST')
EMAIL_PORT = int(os.getenv('EMAIL_PORT'))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS') == 'True'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL')

# ===========================
# Python 3.13 TLS keyfile patch for Django SMTP
# ===========================
if hasattr(smtplib.SMTP, "starttls"):
    sig = inspect.signature(smtplib.SMTP.starttls)
    if "keyfile" not in sig.parameters:
        from django.core.mail.backends import smtp
        old_open = smtp.EmailBackend.open

        def patched_open(self):
            self.connection = self.connection_class(self.host, self.port)
            self.connection.ehlo()
            self.connection.starttls()
            self.connection.ehlo()
            if self.username and self.password:
                self.connection.login(self.username, self.password)
            return True

        smtp.EmailBackend.open = patched_open

# ===========================
# CORS Settings
# ===========================
CORS_ALLOWED_ORIGINS = [
    os.getenv("FRONTEND_URL"),
]
CORS_ALLOW_CREDENTIALS = True

# ===========================
# Password Validation
# ===========================
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ===========================
# Internationalization
# ===========================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# ===========================
# Static Files
# ===========================
STATIC_URL = 'static/'

# ===========================
# Default Auto Field
# ===========================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ===========================
# Frontend URL
# ===========================
FRONTEND_URL = os.getenv("FRONTEND_URL")
-