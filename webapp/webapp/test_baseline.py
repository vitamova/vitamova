from unittest.mock import patch

from django.test import SimpleTestCase


class PreparationTests(SimpleTestCase):
    path = "/general/prepare/"

    def setUp(self):
        mock = patch("webapp.new_views.general.vitalib.Database.Status")
        self.status = mock.start().return_value
        self.addCleanup(mock.stop)

    def test_local_return_path_survives_warm_up(self):
        target = "/review/?language=es"
        self.status.get.return_value = False
        response = self.client.get(self.path, {"redirect_uri": target})
        self.assertEqual(response.context["redirect_uri"], target)
        self.status.get.return_value = True
        self.assertRedirects(self.client.get(self.path, {"redirect_uri": target}),
                             target, fetch_redirect_response=False)

    def test_waiting_and_ready_states_use_local_destinations(self):
        for target in ("https://example.org/", "//example.org", "", "/\\example.org"):
            with self.subTest(target=target):
                self.status.get.return_value = False
                response = self.client.get(self.path, {"redirect_uri": target})
                self.assertEqual(response.context["redirect_uri"], "/")
                self.status.get.return_value = True
                response = self.client.get(self.path, {"redirect_uri": target})
                self.assertEqual(response.url, "/")

    def test_unavailable_database_does_not_return_internal_details(self):
        self.status.start.return_value = {"status": "error", "error": "internal details"}
        response = self.client.post(self.path)
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("internal details", response.content.decode())

    def test_ready(self):
        self.status.start.return_value = {"status": "ok"}
        self.assertEqual(self.client.post(self.path).json()["status"], "ok")

    def test_unavailable_home_sends_user_to_waiting_page(self):
        self.status.get.return_value = False
        self.assertRedirects(self.client.get("/"), self.path, fetch_redirect_response=False)
