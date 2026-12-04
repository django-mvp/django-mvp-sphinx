"""Routes of the component documentation, included under a prefix of the host's choosing."""

from django.urls import path

from mvp_sphinx.components import views

app_name = "components"

urlpatterns = [
    path("", views.ComponentIndexView.as_view(), name="index"),
    path("search/", views.ComponentSearchView.as_view(), name="search"),
    path("<str:name>/", views.ComponentPageView.as_view(), name="component"),
    path("<str:name>/render/", views.ComponentRenderView.as_view(), name="render"),
    path("<str:name>/code/", views.ComponentCodeView.as_view(), name="code"),
    path("<str:name>/uses/", views.ComponentUsesView.as_view(), name="uses"),
]
