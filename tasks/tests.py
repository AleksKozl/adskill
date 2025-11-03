from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from testovoye_zadaniye_adskill.tasks.models import Task
from testovoye_zadaniye_adskill.tasks.tasks import process_task


class TaskModelTest(TestCase):
    def test_create_task(self):
        """Тест создания задачи в базе данных"""
        task = Task.objects.create(
            title="Test Task",
            description="Test Description",
            status="pending"
        )
        self.assertEqual(task.title, "Test Task")
        self.assertEqual(task.status, "pending")
        self.assertIsNotNone(task.created_at)


class TaskAPITest(APITestCase):
    @patch('testovoye_zadaniye_adskill.tasks.views.process_task.delay')
    def test_create_task_via_api_triggers_celery(self, mock_celery):
        """Тест что создание задачи через API запускает Celery задачу"""
        url = reverse('task-list')
        data = {
            'title': 'API Test Task',
            'description': 'API Test Description',
        }
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)

        task_id = Task.objects.first().id
        mock_celery.assert_called_once_with(task_id)

    @patch('testovoye_zadaniye_adskill.tasks.views.process_task.delay')
    def test_create_task_via_api(self, mock_celery):
        """Тест создания задачи через API"""
        url = reverse('task-list')
        data = {
            'title': 'API Test Task',
            'description': 'API Test Description',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.get().title, 'API Test Task')

    def test_get_task_list(self):
        """Тест получения списка задач"""
        Task.objects.create(title="Task 1", description="Desc 1")
        Task.objects.create(title="Task 2", description="Desc 2")

        url = reverse('task-list')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)


class CeleryTaskTest(TestCase):
    @patch('testovoye_zadaniye_adskill.tasks.tasks.time.sleep')
    def test_process_task_success(self, mock_sleep):
        """Тест успешного выполнения Celery задачи"""
        task = Task.objects.create(
            title="Test Task",
            description="Test Description",
            status="pending"
        )

        result = process_task.apply(args=[task.id]).get()

        task.refresh_from_db()

        mock_sleep.assert_called_once_with(2.5)

        self.assertEqual(task.status, 'completed')
        self.assertEqual(result, f"Task {task.id} processed successfully")

    def test_process_task_not_found(self):
        """Тест обработки несуществующей задачи"""
        result = process_task.apply(args=[999]).get()

        self.assertEqual(result, "Task 999 not found")

    @patch('testovoye_zadaniye_adskill.tasks.tasks.time.sleep')
    def test_process_task_exception_handling(self, mock_sleep):
        """Тест обработки исключений в Celery задаче"""
        task = Task.objects.create(
            title="Test Task",
            description="Test Description",
            status="pending"
        )

        mock_sleep.side_effect = Exception("Test error")

        result = process_task.apply(args=[task.id]).get()

        task.refresh_from_db()
        self.assertEqual(task.status, 'failed')
        self.assertIn("Error processing task", result)
