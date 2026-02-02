"""
The Completionist - Project Management for Artists
A Django backend for managing artistic projects with micro-stages and decision locks.
"""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'dev-key-change-in-production')

DEBUG = os.environ.get('DJANGO_DEBUG', 'True').lower() == 'true'

ALLOWED_HOSTS = ['localhost', '127.0.0.1', '*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'core',
    'projects',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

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

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# CORS
CORS_ALLOW_ALL_ORIGINS = True

# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

# Project Settings
MICRO_STAGES = {
    'illustration': [
        {'id': 'sketch', 'name': 'Sketch', 'order': 1},
        {'id': 'lineart', 'name': 'Lineart', 'order': 2},
        {'id': 'flat_colors', 'name': 'Flat Colors', 'order': 3},
        {'id': 'shading', 'name': 'Shading', 'order': 4},
        {'id': 'final', 'name': 'Final Details', 'order': 5},
    ],
    'character_design': [
        {'id': 'silhouette', 'name': 'Silhouette', 'order': 1},
        {'id': 'rough_sketch', 'name': 'Rough Sketch', 'order': 2},
        {'id': 'clean_lineart', 'name': 'Clean Lineart', 'order': 3},
        {'id': 'base_colors', 'name': 'Base Colors', 'order': 4},
        {'id': 'rendering', 'name': 'Rendering', 'order': 5},
    ],
    'concept_art': [
        {'id': 'thumbnails', 'name': 'Thumbnails', 'order': 1},
        {'id': 'rough', 'name': 'Rough Pass', 'order': 2},
        {'id': 'mid_detail', 'name': 'Mid Detail', 'order': 3},
        {'id': 'final_render', 'name': 'Final Render', 'order': 4},
    ],
}

COMMIT_REFLECTION_SECONDS = 60
