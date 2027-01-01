"""The urlconf of a project whose documentation is its main app."""

from django.conf import settings
from django.urls import include, path
from flex_menu import MenuItem
from mvp.mounted import mount
from mvp.views.account import SignInView

from demo import views
from mvp_sphinx.mounted import DocumentationApp

main_docs = DocumentationApp(
    build_dir=settings.BASE_DIR / "tests" / "main-not-built",
    namespace="main",
)
main_docs.menu.append(
    MenuItem(
        name="project-home",
        view_name="overview",
        extra_context={"label": "Project home"},
    )
)

urlpatterns = [
    path("overview/", views.OverviewView.as_view(), name="overview"),
    path("search/", include("mvp.search.urls")),
    path("i18n/", include("django.conf.urls.i18n")),
    path("accounts/login/", SignInView.as_view(), name="account_login"),
    path("accounts/", include("django.contrib.auth.urls")),
    mount("", main_docs, main=True),
]
