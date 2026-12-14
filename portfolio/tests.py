from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Customer, Investment, Stock


class OwnershipBoundaryTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username='alice', password='Test-password-1!')
        self.bob = User.objects.create_user(username='bob', password='Test-password-2!')
        self.admin = User.objects.create_superuser(username='admin', password='Test-password-3!')
        self.alice_customer = self.customer(self.alice, 1)
        self.bob_customer = self.customer(self.bob, 2)
        self.alice_investment = Investment.objects.create(
            customer=self.alice_customer, category='Bond', description='One',
            acquired_value='10.00', recent_value='11.00',
        )
        self.bob_investment = Investment.objects.create(
            customer=self.bob_customer, category='Bond', description='Two',
            acquired_value='20.00', recent_value='21.00',
        )
        self.alice_stock = Stock.objects.create(
            customer=self.alice_customer, symbol='AAA', name='Alice stock',
            shares='1.0', purchase_price='10.00',
        )
        self.bob_stock = Stock.objects.create(
            customer=self.bob_customer, symbol='BBB', name='Bob stock',
            shares='2.0', purchase_price='20.00',
        )
        self.client = APIClient()

    @staticmethod
    def customer(agent, number):
        return Customer.objects.create(
            agent=agent, name=f'Customer {number}', address='1 Main St',
            cust_number=number, city='Omaha', state='NE', zipcode='68102',
            email=f'customer{number}@example.test', cell_phone='555-0100',
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_anonymous_user_cannot_list_records(self):
        for path in ('/api/customers/', '/api/investments/', '/api/stocks/'):
            self.assertIn(self.client.get(path).status_code, (401, 403))

    def test_regular_user_can_list_only_owned_records(self):
        self.authenticate(self.alice)
        for path, own, other in (
            ('/api/customers/', self.alice_customer, self.bob_customer),
            ('/api/investments/', self.alice_investment, self.bob_investment),
            ('/api/stocks/', self.alice_stock, self.bob_stock),
        ):
            ids = [row['pk'] for row in self.client.get(path).data['data']]
            self.assertEqual(ids, [own.pk])
            self.assertNotIn(other.pk, ids)

    def test_regular_user_cannot_read_change_or_delete_other_users_records(self):
        self.authenticate(self.alice)
        for path in (
            f'/api/customers/{self.bob_customer.pk}',
            f'/api/investments/{self.bob_investment.pk}',
            f'/api/stocks/{self.bob_stock.pk}',
        ):
            self.assertEqual(self.client.get(path).status_code, 404)
            self.assertEqual(self.client.put(path, {}, format='json').status_code, 404)
            self.assertEqual(self.client.delete(path).status_code, 404)

    def test_customer_agent_cannot_be_spoofed(self):
        self.authenticate(self.alice)
        payload = {
            'agent': self.bob.pk, 'name': 'New customer', 'address': '2 Main St',
            'cust_number': 3, 'city': 'Omaha', 'state': 'NE', 'zipcode': '68102',
            'email': 'new@example.test', 'cell_phone': '555-0101',
        }
        response = self.client.post('/api/customers/', payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Customer.objects.get(pk=response.data['pk']).agent_id, self.alice.pk)
        payload['agent'] = self.bob.pk
        self.assertEqual(self.client.put(f'/api/customers/{response.data["pk"]}', payload, format='json').status_code, 200)
        self.assertEqual(Customer.objects.get(pk=response.data['pk']).agent_id, self.alice.pk)

    def test_child_records_cannot_be_assigned_to_other_users_customer(self):
        self.authenticate(self.alice)
        investment = {
            'customer': self.bob_customer.pk, 'category': 'Bond', 'description': 'No',
            'acquired_value': '10.00', 'recent_value': '11.00',
        }
        stock = {
            'customer': self.bob_customer.pk, 'symbol': 'NO', 'name': 'No',
            'shares': '1.0', 'purchase_price': '10.00',
        }
        self.assertEqual(self.client.post('/api/investments/', investment, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/stocks/', stock, format='json').status_code, 400)
        self.assertEqual(self.client.put(f'/api/investments/{self.alice_investment.pk}', investment, format='json').status_code, 400)
        self.assertEqual(self.client.put(f'/api/stocks/{self.alice_stock.pk}', stock, format='json').status_code, 400)

    def test_regular_user_can_create_records_for_an_owned_customer(self):
        self.authenticate(self.alice)
        investment = {
            'customer': self.alice_customer.pk, 'category': 'Bond', 'description': 'Allowed',
            'acquired_value': '10.00', 'recent_value': '11.00',
            'acquired_date': '2026-12-13', 'recent_date': '2026-12-13',
        }
        stock = {
            'customer': self.alice_customer.pk, 'symbol': 'YES', 'name': 'Allowed',
            'shares': '1.0', 'purchase_price': '10.00', 'purchase_date': '2026-12-13',
        }
        self.assertEqual(self.client.post('/api/investments/', investment, format='json').status_code, 201)
        self.assertEqual(self.client.post('/api/stocks/', stock, format='json').status_code, 201)
        self.assertEqual(len(self.client.get('/api/mycustomers/').data['data']), 1)

    def test_superuser_can_review_all_records(self):
        self.authenticate(self.admin)
        for path in ('/api/customers/', '/api/investments/', '/api/stocks/'):
            self.assertEqual(len(self.client.get(path).data['data']), 2)
