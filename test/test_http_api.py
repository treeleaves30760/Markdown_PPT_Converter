"""Flask is only needed for these two server entry points."""
from io import BytesIO
import unittest
from unittest.mock import patch

from api.convert import app as api_app
from server import app as server_app
from pptx import Presentation


class EndpointTests(unittest.TestCase):
    routes = [(api_app, '/api/convert'), (server_app, '/convert')]

    def test_preflight_and_bad_input(self):
        for app, path in self.routes:
            client = app.test_client()
            self.assertEqual(client.options(path).status_code, 200)
            for data in [{}, [], {'markdown': 123}, {'markdown': '---'}, {'markdown': '  '}]:
                response = client.post(path, json=data)
                self.assertEqual(response.status_code, 400)
                self.assertIn('error', response.get_json())

    def test_both_endpoints_send_a_readable_attachment(self):
        for app, path in self.routes:
            with app.test_client().post(path, json={'markdown': '# Deck\n---\n## Body'}) as response:
                self.assertEqual(response.status_code, 200)
                self.assertIn('presentation.pptx', response.headers['Content-Disposition'])
                self.assertEqual(response.headers['Access-Control-Allow-Origin'], '*')
                self.assertEqual(len(Presentation(BytesIO(response.data)).slides), 2)

    def test_conversion_failure_is_not_a_success_or_raw_exception(self):
        with patch('src.converter.http_api.MarkdownToPptConverter.build_presentation', side_effect=OSError('internal details')):
            for app, path in self.routes:
                with patch.object(app.logger, 'exception'):
                    response = app.test_client().post(path, json={'markdown': '# Deck'})
                self.assertEqual(response.status_code, 500)
                self.assertNotIn('internal details', response.get_data(as_text=True))

    def test_healthcheck(self):
        self.assertEqual(server_app.test_client().get('/api/healthcheck').get_json(), {'status': 'healthy'})
