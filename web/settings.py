import os
import threading
import time
from pathlib import Path
BASE_DIR=Path(__file__).parent
DEBUG=os.getenv("DEBUG","1")=="1"
SECRET_KEY=os.getenv("SECRET_KEY") or ("dev-only-key" if DEBUG else None)
ALLOWED_HOSTS=os.getenv("ALLOWED_HOSTS","localhost,127.0.0.1").split(",")
SESSION_COOKIE_SECURE=CSRF_COOKIE_SECURE=not DEBUG
ROOT_URLCONF="urls"
INSTALLED_APPS=["django.contrib."+a for a in("auth","contenttypes","sessions","messages","staticfiles")]
INSTALLED_APPS += ["django.contrib.sites","allauth","allauth.account","allauth.socialaccount","allauth.socialaccount.providers.google"]
SITE_ID=1
MIDDLEWARE=["django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","allauth.account.middleware.AccountMiddleware","settings.LoginRateLimitMiddleware"]
TEMPLATES=[{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth"]}}]
DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR/"db.sqlite3"}}
AUTH_PASSWORD_VALIDATORS=[{"NAME":"django.contrib.auth.password_validation."+v} for v in("MinimumLengthValidator","CommonPasswordValidator","NumericPasswordValidator","UserAttributeSimilarityValidator")]
STATIC_URL="static/"
LOGIN_REDIRECT_URL="/"
LOGOUT_REDIRECT_URL="/accounts/login/"
AUTHENTICATION_BACKENDS=[
 "django.contrib.auth.backends.ModelBackend",
 "allauth.account.auth_backends.AuthenticationBackend",
]
SOCIALACCOUNT_PROVIDERS={
 "google":{"APP":{"client_id":os.getenv("GOOGLE_OAUTH_CLIENT_ID",""),"secret":os.getenv("GOOGLE_OAUTH_CLIENT_SECRET","")},
           "SCOPE":["profile","email"],"AUTH_PARAMS":{"access_type":"online"}}
}


class LoginRateLimitMiddleware:
    attempts = {}
    lock = threading.Lock()
    window_seconds = int(os.getenv("LOGIN_RATE_WINDOW_SECONDS", "900"))
    max_attempts = int(os.getenv("LOGIN_RATE_MAX_ATTEMPTS", "5"))

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "POST" and request.path.rstrip("/") in (
            "/accounts/login",
            "/accounts/signup",
        ):
            ip = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
            ip = ip or request.META.get("REMOTE_ADDR", "unknown")
            key = (ip, request.path.rstrip("/"))
            now = time.monotonic()
            with self.lock:
                recent = [
                    timestamp
                    for timestamp in self.attempts.setdefault(key, [])
                    if now - timestamp < self.window_seconds
                ]
                if len(recent) >= self.max_attempts:
                    from django.http import HttpResponse

                    return HttpResponse(
                        "Too many login attempts. Try again later.",
                        status=429,
                        headers={"Retry-After": str(self.window_seconds)},
                    )
                recent.append(now)
                self.attempts[key] = recent
        return self.get_response(request)
