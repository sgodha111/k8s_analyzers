from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .services import analyze_uploaded_file


class AnalyzerServiceTests(TestCase):
    def test_detects_crash_loop(self):
        uploaded = SimpleUploadedFile(
            'pod.log',
            b'Warning BackOff Back-off restarting failed container api\nState: CrashLoopBackOff\n',
            content_type='text/plain',
        )

        result = analyze_uploaded_file(uploaded)

        self.assertEqual(result['overall']['severity'], 'critical')
        self.assertTrue(any(finding['id'] == 'crash_loop' for finding in result['findings']))

    def test_accepts_binary_file_without_crashing(self):
        uploaded = SimpleUploadedFile(
            'dump.bin',
            b'\x00\x01\x02\x03\x04',
            content_type='application/octet-stream',
        )

        result = analyze_uploaded_file(uploaded)

        self.assertEqual(result['findings'], [])
        self.assertEqual(result['overall']['severity'], 'info')


class AnalyzerViewTests(TestCase):
    def test_homepage_loads(self):
        response = self.client.get(reverse('analyzer:index'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'K8s LogPilot')

    def test_upload_runs_analysis(self):
        uploaded = SimpleUploadedFile(
            'events.log',
            b'Warning FailedScheduling 0/3 nodes are available: Insufficient cpu.\n',
            content_type='text/plain',
        )

        response = self.client.post(
            reverse('analyzer:index'),
            {'log_file': uploaded, 'context_notes': 'default namespace'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pod cannot be scheduled onto a node')
        self.assertContains(response, 'Clear Analysis')

    def test_clear_analysis_returns_blank_screen(self):
        response = self.client.get(reverse('analyzer:index'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ready for analysis')
        self.assertNotContains(response, 'Clear Analysis')

    def test_sample_result_page_loads(self):
        response = self.client.get(reverse('analyzer:sample_result'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Container is repeatedly restarting')
        self.assertContains(response, 'Clear Analysis')
