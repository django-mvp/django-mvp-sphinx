"""The suite's urlconf with one route to whichever MCP server a test is using."""

from django.http import HttpRequest, HttpResponse
from django.urls import path

from tests.urls import urlpatterns as suite_urlpatterns

servers: dict[str, object] = {}


def mcp(request: HttpRequest) -> HttpResponse:
    return servers["current"](request)


urlpatterns = [*suite_urlpatterns, path("mcp/", mcp, name="mcp")]
