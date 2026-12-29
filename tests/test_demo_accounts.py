"""The demo project's sign-in accounts and the name it gives its site."""

import pytest
from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from django.core.management import call_command
from django.core.management.base import CommandError
from django.urls import reverse

from demo.apps import name_the_site
from demo.management.commands.seed_demo import ACCOUNTS, PASSWORD

User = get_user_model()
FLAGS = {
    "regular.user@example.com": (False, False),
    "staff.user@example.com": (True, False),
    "super.user@example.com": (True, True),
}


def accounts() -> dict[str, tuple[bool, bool]]:
    return {
        each.get_username(): (each.is_staff, each.is_superuser)
        for each in User.objects.all()
    }


@pytest.fixture
def debug(settings) -> None:
    settings.DEBUG = True


class TestSeedDemo:
    def test_it_creates_the_three_accounts(self, db, debug) -> None:
        call_command("seed_demo", verbosity=0)

        assert accounts() == FLAGS

    def test_each_account_signs_in_with_the_password(self, db, debug, client) -> None:
        call_command("seed_demo", verbosity=0)

        assert all(
            client.login(username=email, password=PASSWORD) for email, _ in ACCOUNTS
        )

    def test_a_second_run_restores_what_was_changed(self, db, debug) -> None:
        call_command("seed_demo", verbosity=0)
        changed = User.objects.get(username="staff.user@example.com")
        changed.is_staff = False
        changed.is_superuser = True
        changed.set_password("another")
        changed.save()

        call_command("seed_demo", verbosity=0)

        assert accounts() == FLAGS
        assert User.objects.get(username="staff.user@example.com").check_password(
            PASSWORD
        )

    def test_it_refuses_without_debug(self, db, settings) -> None:
        settings.DEBUG = False

        with pytest.raises(CommandError, match="DEBUG"):
            call_command("seed_demo", verbosity=0)

        assert User.objects.count() == 0


class TestTheSiteName:
    def test_migrating_names_the_site(self, db, settings) -> None:
        assert Site.objects.get(pk=settings.SITE_ID).name == "django-mvp-sphinx"

    def test_the_hook_renames_a_site_that_has_another_name(self, db, settings) -> None:
        Site.objects.filter(pk=settings.SITE_ID).update(name="example.com")

        name_the_site(sender=None)

        assert Site.objects.get(pk=settings.SITE_ID).name == "django-mvp-sphinx"

    def test_a_pages_title_carries_the_name(self, client, db) -> None:
        response = client.get(reverse("overview"))

        assert "django-mvp-sphinx" in response.content.decode().split("</title>")[0]
