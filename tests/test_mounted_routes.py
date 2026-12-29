"""What a documentation app does with its name, its routes and its place in a site."""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from mvp_sphinx.mounted import DocumentationApp
from tests.urls_main import main_docs


@pytest.fixture(scope="session")
def contents_page_build(sphinx_json_build):
    return sphinx_json_build("contents-page")


@pytest.fixture
def contents_page_app(contents_page_build, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", contents_page_build)
    return docs


class TestMenuEntryName:
    def test_an_app_created_with_a_name_carries_it(self, tmp_path) -> None:
        app = DocumentationApp(build_dir=tmp_path, name="Operations manual")

        assert str(app.menu_item().extra_context["label"]) == "Operations manual"

    def test_the_default_app_is_called_documentation(self, tmp_path) -> None:
        app = DocumentationApp(build_dir=tmp_path)

        assert str(app.menu_item().extra_context["label"]) == "Documentation"


class TestAPageAtTheBranchAddress:
    def test_the_address_answers_the_sidebars_branch_not_the_page(
        self, client, db, contents_page_app
    ) -> None:
        response = client.get("/docs/contents/")

        assert response.status_code == 404

    def test_the_other_pages_are_served(self, client, db, contents_page_app) -> None:
        assert client.get("/docs/").status_code == 200


@pytest.mark.urls("tests.urls_main")
class TestTheDocsAsTheMainApp:
    @pytest.fixture
    def main_app(self, db, guide_build, monkeypatch):
        monkeypatch.setattr(main_docs, "build_dir", guide_build)
        return main_docs

    def links(self, response) -> list[str]:
        soup = BeautifulSoup(response.content, "html.parser")
        nav = soup.find("nav", attrs={"aria-label": str(main_docs.name)})
        assert nav is not None, "the page draws no menu of the documentation"
        return [link["href"] for link in nav.select("a[href]")]

    def test_a_page_no_app_serves_draws_the_documentation_menu(
        self, client, main_app
    ) -> None:
        response = client.get(reverse("overview"))

        assert "/page/" in self.links(response)

    def test_it_draws_the_projects_own_entries_with_it(self, client, main_app) -> None:
        response = client.get(reverse("overview"))

        assert reverse("overview") in self.links(response)

    def test_its_own_pages_draw_the_same_menu(self, client, main_app) -> None:
        response = client.get("/page/")

        assert reverse("overview") in self.links(response)
