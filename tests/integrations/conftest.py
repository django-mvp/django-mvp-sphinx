"""Fixtures for the django-mcpz integration: a real server, called as a client would."""

import json

import pytest
from django_mcpz.server import MCPServer, public


class Assistant:
    """Posts JSON-RPC to a server the way an MCP client does."""

    def __init__(self, client, server):
        self.client = client
        self.server = server
        self.count = 0

    def call(self, method, params=None):
        self.count += 1
        response = self.client.post(
            "/mcp/",
            data=json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": self.count,
                    "method": method,
                    "params": params or {},
                }
            ),
            content_type="application/json",
        )
        return response.json()

    def tools(self):
        return {
            tool["name"]: tool for tool in self.call("tools/list")["result"]["tools"]
        }


@pytest.fixture
def server():
    """A server of this test's own: a namespace can be registered once on each."""
    return MCPServer(name="test", version="1", auth=public)


@pytest.fixture
def assistant(server, client, settings, db):
    from tests.integrations import urls

    settings.ROOT_URLCONF = "tests.integrations.urls"
    urls.servers["current"] = server
    return Assistant(client, server)
