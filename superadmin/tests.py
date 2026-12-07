from django.test import TestCase

from accounts.models import User
from tenants.models import Tenant


class SuperAdminAccessTests(TestCase):
    def setUp(self):
        self.t = Tenant.objects.create(name="X", slug="x", status="active",
                                       paid_until="2999-01-01T00:00:00Z")
        User.objects.create_user(username="own@x", email="own@x", password="Pass12345!",
                                 role="owner", tenant=self.t)
        User.objects.create_user(username="sa@platform", email="sa@platform",
                                 password="Pass12345!", role="super_admin")

    def test_owner_gets_403_on_platform(self):
        self.client.login(username="own@x", password="Pass12345!")
        self.assertEqual(self.client.get("/platform/").status_code, 403)

    def test_super_admin_can_open_platform(self):
        self.client.login(username="sa@platform", password="Pass12345!")
        self.assertEqual(self.client.get("/platform/").status_code, 200)