"""The urlconf of a project that draws its pages with views of its own."""

from django.conf import settings
from mvp.mounted import mount

from mvp_sphinx.mounted import DocumentationApp
from mvp_sphinx.views import PageView
from tests.urls import urlpatterns as suite_urlpatterns


class GuidePageView(PageView):
    """The README's example: leave "On this page" off a page that asks for it."""

    def get_headings(self):
        if "hide_on_this_page" in (self.page_data.get("meta") or {}):
            return []
        return super().get_headings()


class OwnPageView(PageView):
    """A view that changes the tab, the trail and the head, from its own template."""

    template_name = "view_class/page.html"

    def get_page_title(self):
        return f"read {self.page_data['current_page_name']}"

    def get_breadcrumbs(self):
        return [{"text": "start"}, {"text": self.page_data["current_page_name"]}]

    def get_meta_tags(self):
        return [{"name": "read-page", "content": self.page_data["current_page_name"]}]


class NavigationPageView(PageView):
    """A view whose template replaces the page's content and keeps its navigation."""

    template_name = "view_class/navigation.html"


own = DocumentationApp(
    build_dir=settings.BASE_DIR / "tests" / "own-not-built",
    namespace="own",
    view_class=OwnPageView,
)
guided = DocumentationApp(
    build_dir=settings.BASE_DIR / "tests" / "guided-not-built",
    namespace="guided",
    view_class=GuidePageView,
)

navigating = DocumentationApp(
    build_dir=settings.BASE_DIR / "tests" / "navigating-not-built",
    namespace="navigating",
    view_class=NavigationPageView,
    edit_url="https://example.com/edit/{path}",
)

urlpatterns = [
    *suite_urlpatterns,
    mount("own/", own),
    mount("guided/", guided),
    mount("navigation/", navigating),
]
