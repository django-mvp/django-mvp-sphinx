"""Settings for the demo project, a demonstration target that is never deployed."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-demo-project-only"

DEBUG = True

# The development server is reached over the network by hostname, not only at
# localhost. DEBUG auto-allows localhost and nothing else, so a bare list here
# answers any other hostname with 400 Bad Request.
ALLOWED_HOSTS = ["*"]

# The development server speaks plain HTTP. A cookie marked Secure is discarded
# by the browser, which leaves GET pages rendering perfectly while every form
# post comes back 403.
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# Own apps first so demo/templates/base.html wins over the libraries' copies.
# A template here named after one django-mvp ships replaces it everywhere.
INSTALLED_APPS = [
    "demo",
    "mvp_sphinx",
    # PROTOTYPE: component documentation pages.
    "mvp_sphinx.components",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.sites",
    "django.contrib.staticfiles",
    "mvp",
    # Below "mvp": both ship an icon component, and django-mvp's has to be the
    # one the template loader finds.
    "daisy_cotton",
    # Stacks the parts of django-mvp's cards and dialogs, and lays out the page.
    "mvp_layout",
    "easy_icons",
    "crispy_forms",
    "mvp_forms",
    "flex_menu",
    "django_cotton",
    # Where django-mvp keeps each person's preferences, on the user model.
    "object_preferences",
    # Reloads the browser on a change to a template, a stylesheet or Python. It
    # arrives with the shared development bundle rather than a pin of its own,
    # and its middleware removes itself from the chain unless DEBUG is on.
    "django_browser_reload",
]

SITE_ID = 1

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    # Picks the reader's language: the language switcher's cookie, then the
    # browser's Accept-Language, then LANGUAGE_CODE. The guide follows it.
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    # The shell puts the site's name in every page title, reading it from
    # request.site. This middleware is what puts it there.
    "django.contrib.sites.middleware.CurrentSiteMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # Shows a signed-in person times in their timezone and pages in their
    # language. It reads the user, so it sits below authentication.
    "mvp.middleware.PreferencesMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Last, because it rewrites the response body to insert its script tag and
    # anything that encodes or compresses the body has to run after it.
    "django_browser_reload.middleware.BrowserReloadMiddleware",
]

# A live example is a page of this site shown in a frame on a documentation
# page. Django refuses every frame by default; this allows the site to frame
# its own pages and nobody else to.
X_FRAME_OPTIONS = "SAMEORIGIN"

ROOT_URLCONF = "demo.urls"

# django-mvp stores each person's preferences on the user model, so the demo has
# one of its own.
AUTH_USER_MODEL = "demo.User"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "mvp.context_processors.mvp_config",
            ],
        },
    },
]

WSGI_APPLICATION = "demo.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "demo.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS: list[dict] = []

LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"

CRISPY_ALLOWED_TEMPLATE_PACKS = ["daisyui"]
CRISPY_TEMPLATE_PACK = "daisyui"

# Which class draws the sidebar tree declared in demo/menus.py and the
# documentation's contents, and which draws the dock shown below the sidebar
# breakpoint.
FLEX_MENUS = {
    "renderers": {
        "sidebar": "mvp_sphinx.renderers.SidebarRenderer",
        "dock": "mvp.renderers.MobileFooterNavRenderer",
    },
    "log_url_failures": DEBUG,
}

# Icons are referenced by name. django-mvp's pack covers the names the shell
# uses for itself; anything this project names goes on top of it. An
# unregistered name raises rather than drawing nothing.
EASY_ICONS = {
    "default": {
        "renderer": "easy_icons.renderers.ProviderRenderer",
        "config": {"tag": "i"},
        "packs": ["mvp.utils.BS5_ICONS"],
        "icons": {
            "overview": "bi bi-house",
            "book": "bi bi-book",
            # PROTOTYPE: component documentation.
            "components": "bi bi-grid-1x2",
            "sliders": "bi bi-sliders",
        },
    },
}

# Deep-merged over django-mvp's defaults, so only the differences appear here.
MVP_CONFIG = {
    "layout": {
        "sidebar": {
            "title": "django-mvp-sphinx",
        },
        # The site's search, in place of each documentation app's own: the
        # documentation apps are kinds of result in it.
        # PROTOTYPE: the component pages draw their props form in the right
        # sidebar, which sits beside the canvas on a laptop and folds away
        # from the Props button in the canvas toolbar.
        "secondary_sidebar": {"breakpoint": "lg", "label": "Props", "width": "20rem"},
        "navbar": {
            "end": [
                "mvp.actions.search",
                # PROTOTYPE: the language and theme buttons were drawn twice:
                # here and in navbar.actions, which holds them by default.
                "mvp.actions.login",
            ],
        },
    },
    "theme": {
        # Several to switch between, so what this package renders can be looked
        # at light and dark without editing a setting.
        "choices": ["light", "dark", "corporate", "dracula"],
    },
}

STATIC_URL = "/static/"

USE_TZ = True
USE_I18N = True
LANGUAGE_CODE = "en-us"
# The site's languages. The guide is translated into German only, so a reader
# who picks Italian gets the English guide.
LANGUAGES = [("en", "English"), ("de", "Deutsch"), ("it", "Italiano")]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
