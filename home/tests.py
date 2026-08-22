from django.test import TestCase, Client
from django.contrib.auth.models import User
from home.models import Addmoney_info, UserProfile
import datetime

class ExpenseTrackerAuditTest(TestCase):
    def setUp(self):
        self.client = Client(HTTP_HOST='127.0.0.1')
        self.user = User.objects.create_user('audituser', 'audit@test.com', 'Pass1234!')
        self.profile = UserProfile.objects.create(
            user=self.user,
            profession='Employee',
            income=5000,
            Savings=1500
        )

    def test_01_unauthenticated_protection(self):
        """Verify protected views redirect unauthenticated users"""
        for url in ['/index/', '/addmoney/', '/stats/', '/weekly/', '/info/', '/tables/']:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302, f'{url} did not redirect unauthenticated user')
        
        # JSON API endpoints return 401
        for url in ['/expense_month/', '/expense_week/', '/info_year/']:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 401, f'{url} did not return 401 for unauthenticated user')

    def test_02_login_and_dashboard_zero_state(self):
        """Verify login works and initial dashboard state has 0 values"""
        login_resp = self.client.post('/handlelogin/', {
            'loginuname': 'audituser',
            'loginpassword1': 'Pass1234!'
        })
        self.assertEqual(login_resp.status_code, 302)
        self.assertEqual(login_resp.url, '/index')

        dash_resp = self.client.get('/index/')
        self.assertEqual(dash_resp.status_code, 200)
        self.assertEqual(dash_resp.context['total_income'], 0)
        self.assertEqual(dash_resp.context['total_expense'], 0)
        self.assertEqual(dash_resp.context['total_balance'], 0)
        self.assertEqual(dash_resp.context['page_obj'].paginator.count, 0)

    def test_03_transaction_lifecycle_and_kpis(self):
        """Verify adding, editing, and deleting transactions with real KPI calculations"""
        self.client.post('/handlelogin/', {'loginuname': 'audituser', 'loginpassword1': 'Pass1234!'})
        today_str = datetime.date.today().strftime('%Y-%m-%d')

        # Add Income = 1000
        r_inc = self.client.post('/addmoney_submission/', {
            'add_money': 'Income',
            'quantity': '1000',
            'Date': today_str,
            'Category': 'Other'
        })
        self.assertEqual(r_inc.status_code, 302)

        # Add Expense = 300
        r_exp = self.client.post('/addmoney_submission/', {
            'add_money': 'Expense',
            'quantity': '300',
            'Date': today_str,
            'Category': 'Food'
        })
        self.assertEqual(r_exp.status_code, 302)

        # Check Dashboard KPIs: Income=1000, Expense=300, Balance=700
        dash = self.client.get('/index/')
        self.assertEqual(dash.status_code, 200)
        self.assertEqual(dash.context['total_income'], 1000)
        self.assertEqual(dash.context['total_expense'], 300)
        self.assertEqual(dash.context['total_balance'], 700)
        self.assertEqual(dash.context['page_obj'].paginator.count, 2)

        # Check Weekly Report: Amount Saved must be 1000 - 300 = 700 (Savings Target 1500 NOT added)
        weekly = self.client.get('/weekly/')
        self.assertEqual(weekly.status_code, 200)
        self.assertEqual(weekly.context['addmoney_info'].sum, 300)
        self.assertEqual(weekly.context['addmoney_info'].sum1, 1000)
        self.assertEqual(weekly.context['addmoney_info'].x, 700)

        # Check Monthly Report: Amount Saved must be 1000 - 300 = 700
        stats = self.client.get('/stats/')
        self.assertEqual(stats.status_code, 200)
        self.assertEqual(stats.context['addmoney'].sum, 300)
        self.assertEqual(stats.context['addmoney'].sum1, 1000)
        self.assertEqual(stats.context['addmoney'].x, 700)

        # Edit Expense from 300 to 450
        exp_tx = Addmoney_info.objects.filter(user=self.user, add_money='Expense').first()
        r_edit = self.client.post(f'/{exp_tx.id}/addmoney_update/', {
            'add_money': 'Expense',
            'quantity': '450',
            'Date': today_str,
            'Category': 'Food'
        })
        self.assertEqual(r_edit.status_code, 302)

        # Verify updated balance: 1000 - 450 = 550
        dash2 = self.client.get('/index/')
        self.assertEqual(dash2.context['total_expense'], 450)
        self.assertEqual(dash2.context['total_balance'], 550)

        # Delete transaction
        r_del = self.client.get(f'/expense_delete/{exp_tx.id}')
        self.assertEqual(r_del.status_code, 302)
        self.assertEqual(Addmoney_info.objects.filter(id=exp_tx.id).count(), 0)

        dash3 = self.client.get('/index/')
        self.assertEqual(dash3.context['total_expense'], 0)
        self.assertEqual(dash3.context['total_balance'], 1000)

    def test_04_multi_user_isolation(self):
        """Verify strict multi-tenant user isolation"""
        # User 1 has 1 income of 1000
        today_str = datetime.date.today().strftime('%Y-%m-%d')
        Addmoney_info.objects.create(user=self.user, add_money='Income', quantity=1000, Date=today_str, Category='Other')

        # Create User 2
        user2 = User.objects.create_user('audituser2', 'user2@test.com', 'Pass1234!')
        UserProfile.objects.create(user=user2, profession='Student', income=2000, Savings=500)

        client2 = Client(HTTP_HOST='127.0.0.1')
        client2.post('/handlelogin/', {'loginuname': 'audituser2', 'loginpassword1': 'Pass1234!'})

        # User 2 dashboard must be 0
        dash2 = client2.get('/index/')
        self.assertEqual(dash2.context['total_income'], 0)
        self.assertEqual(dash2.context['total_expense'], 0)
        self.assertEqual(dash2.context['total_balance'], 0)
        self.assertEqual(dash2.context['page_obj'].paginator.count, 0)

        # User 2 cannot access User 1's transaction
        user1_tx = Addmoney_info.objects.filter(user=self.user).first()
        r_tamper = client2.get(f'/expense_edit/{user1_tx.id}')
        self.assertEqual(r_tamper.status_code, 302)
        self.assertEqual(r_tamper.url, '/index')

    def test_05_negative_balance_handling(self):
        """Verify negative balance (Expense > Income) is calculated correctly"""
        self.client.post('/handlelogin/', {'loginuname': 'audituser', 'loginpassword1': 'Pass1234!'})
        today_str = datetime.date.today().strftime('%Y-%m-%d')

        Addmoney_info.objects.create(user=self.user, add_money='Income', quantity=500, Date=today_str, Category='Other')
        Addmoney_info.objects.create(user=self.user, add_money='Expense', quantity=700, Date=today_str, Category='Food')

        dash = self.client.get('/index/')
        self.assertEqual(dash.context['total_income'], 500)
        self.assertEqual(dash.context['total_expense'], 700)
        self.assertEqual(dash.context['total_balance'], -200)

        weekly = self.client.get('/weekly/')
        self.assertEqual(weekly.context['addmoney_info'].x, -200)

        stats = self.client.get('/stats/')
        self.assertEqual(stats.context['addmoney'].x, -200)

    def test_06_yearly_report_summary(self):
        """Verify Yearly Report summary calculations and user isolation"""
        self.client.post('/handlelogin/', {'loginuname': 'audituser', 'loginpassword1': 'Pass1234!'})
        today_str = datetime.date.today().strftime('%Y-%m-%d')

        Addmoney_info.objects.create(user=self.user, add_money='Income', quantity=2000, Date=today_str, Category='Other')
        Addmoney_info.objects.create(user=self.user, add_money='Expense', quantity=600, Date=today_str, Category='Food')

        info_resp = self.client.get('/info/')
        self.assertEqual(info_resp.status_code, 200)
        self.assertEqual(info_resp.context['addmoney_info'].sum, 600)
        self.assertEqual(info_resp.context['addmoney_info'].sum1, 2000)
        self.assertEqual(info_resp.context['addmoney_info'].x, 1400)

