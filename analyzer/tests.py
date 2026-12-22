from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .academic import hypothesis_test, matrix_operation

class AcademicCalculationsTests(TestCase):
    def test_t_test_detects_difference(self):
        r=hypothesis_test('t',[10,11,12,13,14],0,.05)
        self.assertTrue(r['reject'])
        self.assertLess(r['p_value'],.05)
    def test_t_test_rejects_invalid_sample(self):
        with self.assertRaises(ValueError): hypothesis_test('t',[1],0,.05)
    def test_z_requires_population_sigma(self):
        with self.assertRaises(ValueError): hypothesis_test('z',[1,2,3])
    def test_determinant(self):
        self.assertAlmostEqual(matrix_operation([[1,2],[3,4]],'det')['result'],-2)
    def test_inverse(self):
        r=matrix_operation([[1,2],[3,4]],'inverse')['result']
        self.assertAlmostEqual(r[0][0],-2)
    def test_singular_inverse_rejected(self):
        with self.assertRaises(ValueError): matrix_operation([[1,2],[2,4]],'inverse')
    def test_rref(self):
        r=matrix_operation([[1,2],[3,4]],'rref')['result']
        self.assertEqual(r,[[1.0,0.0],[0.0,1.0]])

class AcademicViewsTests(TestCase):
    def test_labs_require_login(self):
        self.assertEqual(self.client.get(reverse('statistics_lab')).status_code,302)
        self.assertEqual(self.client.get(reverse('linear_algebra_lab')).status_code,302)
    def test_statistics_lab_post(self):
        u=get_user_model().objects.create_user(username='tester',password='safe-password-123')
        self.client.force_login(u)
        r=self.client.post(reverse('statistics_lab'),{'kind':'t','values':'10,11,12,13,14','mu0':'0','alpha':'0.05'})
        self.assertEqual(r.status_code,200)
        self.assertContains(r,'p-value')
    def test_linear_lab_post(self):
        u=get_user_model().objects.create_user(username='tester2',password='safe-password-123')
        self.client.force_login(u)
        r=self.client.post(reverse('linear_algebra_lab'),{'matrix':'1,2;3,4','operation':'det'})
        self.assertEqual(r.status_code,200)
        self.assertContains(r,'Déterminant')

class AdditionalCourseCalculationsTests(TestCase):
    def test_confidence_interval_contains_sample_mean(self):
        from .academic import confidence_interval
        r=confidence_interval([1,2,3,4,5],.05)
        self.assertLessEqual(r['lower'],r['mean'])
        self.assertGreaterEqual(r['upper'],r['mean'])
    def test_chi_square_course_example(self):
        from .academic import chi_square_independence
        r=chi_square_independence([[45,55],[65,35]],.05)
        self.assertAlmostEqual(r['statistic'],8.0808,places=3)
        self.assertTrue(r['reject'])

class TwoRoleAccessTests(TestCase):
    def test_public_registration_creates_user_not_admin(self):
        response = self.client.post(reverse('register'), {
            'username': 'newmember', 'email': 'member@example.com',
            'password1': 'A-very-strong-password-2026!',
            'password2': 'A-very-strong-password-2026!',
        })
        self.assertEqual(response.status_code, 302)
        member = get_user_model().objects.get(username='newmember')
        self.assertFalse(member.is_staff)
        self.assertFalse(member.is_superuser)

    def test_admin_dashboard_is_not_available_to_regular_user(self):
        member = get_user_model().objects.create_user(username='member', password='safe-password-123')
        self.client.force_login(member)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_admin_dashboard_available_to_staff(self):
        admin = get_user_model().objects.create_user(username='siteadmin', password='safe-password-123', is_staff=True)
        self.client.force_login(admin)
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Tableau de bord Admin')

    def test_admin_can_toggle_regular_user_active_status(self):
        admin = get_user_model().objects.create_user(username='siteadmin', password='safe-password-123', is_staff=True)
        member = get_user_model().objects.create_user(username='member', password='safe-password-123')
        self.client.force_login(admin)
        response = self.client.post(reverse('admin_toggle_user', args=[member.pk]))
        self.assertEqual(response.status_code, 302)
        member.refresh_from_db()
        self.assertFalse(member.is_active)

    def test_regular_user_cannot_toggle_another_user(self):
        member = get_user_model().objects.create_user(username='member', password='safe-password-123')
        other = get_user_model().objects.create_user(username='other', password='safe-password-123')
        self.client.force_login(member)
        response = self.client.post(reverse('admin_toggle_user', args=[other.pk]))
        self.assertEqual(response.status_code, 302)
        other.refresh_from_db()
        self.assertTrue(other.is_active)
