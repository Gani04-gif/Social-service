import unittest

from app import app


class NightLiftAppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload['status'], 'ok')
        self.assertEqual(payload['service'], 'NightLift API')

    def test_estimate_endpoint(self):
        response = self.client.get('/api/estimate?origin=Tech%20Hub&destination=Rosewood')
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertIn('estimated_fare', payload)
        self.assertEqual(payload['currency'], 'INR')

    def test_ride_request_and_otp(self):
        ride_response = self.client.post('/api/ride/request', json={'pickup': 'Metro', 'destination': 'Campus'})
        self.assertEqual(ride_response.status_code, 200)
        ride_payload = ride_response.get_json()
        self.assertTrue(ride_payload['success'])

        verify_response = self.client.post('/api/otp/verify', json={'otp': '4821'})
        self.assertEqual(verify_response.status_code, 200)
        self.assertTrue(verify_response.get_json()['success'])

    def test_register_and_login_flow(self):
        register_response = self.client.post('/api/auth/register', json={
            'full_name': 'Aisha Khan',
            'phone': '9876543210',
            'password': 'strongpass',
            'role': 'passenger'
        })
        self.assertEqual(register_response.status_code, 200)
        self.assertTrue(register_response.get_json()['success'])

        login_response = self.client.post('/api/auth/login', json={
            'phone': '9876543210',
            'password': 'strongpass'
        })
        self.assertEqual(login_response.status_code, 200)
        self.assertTrue(login_response.get_json()['success'])

    def test_passenger_dashboard(self):
        response = self.client.get('/api/dashboard/passenger')
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertIn('wallet_balance', payload)
        self.assertIn('ride_history', payload)

    def test_nearby_rides_endpoint(self):
        response = self.client.get('/api/rides/nearby')
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload['success'])
        self.assertTrue(payload['rides'])

    def test_dashboard_summary_endpoint(self):
        response = self.client.get('/api/dashboard/summary')
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload['success'])
        self.assertIn('wallet_balance', payload)
        self.assertIn('notifications', payload)
        self.assertIn('nearby_drivers', payload)

    def test_customer_login_details_endpoint(self):
        response = self.client.post('/api/customer/login-details', json={
            'full_name': 'Rohan Verma',
            'phone': '8888888888',
            'email': 'rohan@example.com',
            'password': 'securepass',
            'city': 'Bengaluru',
            'emergency_contact': '9999999999'
        })
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload['success'])
        self.assertEqual(payload['phone'], '8888888888')


if __name__ == '__main__':
    unittest.main()
