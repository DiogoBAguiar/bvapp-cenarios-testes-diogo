"""
Configuração do mini projeto BVapp — Ativos (inversores e marcas).

Autor: Diogo Bruno Ferreira Martins de Aguiar

Não há banco de dados: os cadastros ficam em arquivos JSON na pasta
indicada por BVAPP_DADOS_DIR, a sessão fica em cookie assinado e as
mensagens em cookie.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    "BVAPP_SECRET_KEY", "chave-de-desenvolvimento-somente-para-a-disciplina"
)
DEBUG = os.environ.get("BVAPP_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]", "testserver"]

INSTALLED_APPS = [
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "nucleo",
    "contas",
    "ativos",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "contas.middleware.UsuarioMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Sem banco de dados (orientação da atividade): os dados ficam em JSON.
DATABASES = {}
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# Prepara uma falha na geração de arquivos (UCS007/UCS010 [A3][A4]).
BVAPP_SIMULAR_FALHA_EXPORTACAO = os.environ.get("BVAPP_SIMULAR_FALHA_EXPORTACAO") == "1"

# Pasta dos arquivos JSON (marcas, inversores, usuários e auditoria).
BVAPP_DADOS_DIR = Path(os.environ.get("BVAPP_DADOS_DIR", BASE_DIR / "dados"))
