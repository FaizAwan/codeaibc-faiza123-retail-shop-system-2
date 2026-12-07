from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from tenants.models import Tenant


class LoginRedirectTests(TestCase):
    def setUp(self):
        self.t = Tenant.objects.create(name="A", slug="a", status="active")
        self.owner = User.objects.create_user(
            username="o@a.pk", email="o@a.pk", password="Pass12345!", role="owner", tenant=self.t
        )

    def test_owner_redirects_to_owner_dashboard(self):
        resp = self.client.post(
            reverse("accounts:login"), {"username": "o@a.pk", "password": "Pass12345!"}
        )
        self.assertRedirects(resp, reverse("reports:owner_dashboard"), fetch_redirect_response=False)