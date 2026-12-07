from django.test import TestCase


class PublicSiteTests(TestCase):
    def test_pages_render(self):
        for url in ["/", "/about/", "/features/", "/services/", "/contact/"]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, url)

    def test_contact_saves_message(self):
        resp = self.client.post("/contact/", {
            "name": "Ali", "email": "ali@example.com", "phone": "",
            "subject": "Demo", "message": "I want a demo please.", "website": "",
        })
        self.assertEqual(resp.json()["ok"], True)
        from website.models import ContactMessage
        self.assertTrue(ContactMessage.objects.filter(email="ali@example.com").exists())

    def test_honeypot_drops_silently(self):
        from website.models import ContactMessage
        self.client.post("/contact/", {
            "name": "Bot", "email": "bot@example.com", "subject": "x",
            "message": "buy cheap stuff now!!", "website": "http://spam",
        })
        self.assertFalse(ContactMessage.objects.filter(email="bot@example.com").exists())