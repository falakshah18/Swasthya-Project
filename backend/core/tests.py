import json
from django.test import TestCase, Client
from django.contrib.auth import get_user_model

User = get_user_model()


class HealthAndPagesTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_health_check(self):
        response = self.client.get('/api/health/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data.get('status'), 'ok')

    def test_landing_and_app_pages(self):
        for url in ['/', '/app/', '/login/', '/signup/', '/admin-login/']:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"Failed on {url}")

    def test_facilities_endpoint(self):
        res = self.client.get('/api/facilities/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('facilities', res.json())


class TriageChatTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_chat_requires_message(self):
        res = self.client.post(
            '/api/chat/',
            data=json.dumps({'message': ''}),
            content_type='application/json',
        )
        self.assertEqual(res.status_code, 400)

    def test_chat_emergency_detection(self):
        res = self.client.post(
            '/api/chat/',
            data=json.dumps({'message': 'severe chest pain and breathing problem', 'language': 'en'}),
            content_type='application/json',
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data.get('urgency'), 'EMERGENCY')

    def test_chat_clear_session(self):
        res = self.client.post(
            '/api/chat/',
            data=json.dumps({'message': '/clear_session'}),
            content_type='application/json',
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get('cleared'))


class SecurityAndAuthTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.patient_user = User.objects.create_user(
            username='patient1',
            password='StrongPassword123!',
            user_type='patient',
            phone='+919876543210',
        )
        self.asha_user = User.objects.create_user(
            username='asha1',
            password='StrongPassword123!',
            user_type='asha',
            phone='+919876543211',
        )
        self.admin_user = User.objects.create_user(
            username='realadmin',
            password='StrongPassword123!',
            user_type='admin',
            is_staff=True,
            phone='+919876543212',
        )

    def test_patients_api_blocks_unauthenticated(self):
        res = self.client.get('/api/patients/')
        self.assertEqual(res.status_code, 401)

    def test_patients_api_blocks_regular_patient(self):
        self.client.login(username='patient1', password='StrongPassword123!')
        res = self.client.get('/api/patients/')
        self.assertEqual(res.status_code, 403)

    def test_patients_api_allows_asha_worker(self):
        self.client.login(username='asha1', password='StrongPassword123!')
        res = self.client.get('/api/patients/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('patients', res.json())

    def test_admin_backdoor_rejected(self):
        res = self.client.post('/admin-login/', {'username': 'admin', 'password': 'admin'})
        self.assertEqual(res.status_code, 200)
        self.assertFalse(self.client.session.get('is_custom_admin', False))

    def test_admin_dashboard_requires_staff_or_admin(self):
        res = self.client.get('/dashboard/')
        self.assertEqual(res.status_code, 302)

        self.client.login(username='realadmin', password='StrongPassword123!')
        res = self.client.get('/dashboard/')
        self.assertEqual(res.status_code, 200)
