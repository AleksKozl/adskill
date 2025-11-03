import time
from celery import shared_task
from django.utils import timezone
from .models import Task


@shared_task
def process_task(task_id):
    """
    Celery задача для обработки задачи.
    Имитирует обработку в течение 2.5 секунд и обновляет статус.
    """
    try:
        task = Task.objects.get(id=task_id)

        task.status = 'in_progress'
        task.save()

        time.sleep(2.5)

        task.status = 'completed'
        task.updated_at = timezone.now()
        task.save()

        return f"Task {task_id} processed successfully"

    except Task.DoesNotExist:
        return f"Task {task_id} not found"
    except Exception as e:
        try:
            task = Task.objects.get(id=task_id)
            task.status = 'failed'
            task.save()
        except Task.DoesNotExist:
            pass
        return f"Error processing task {task_id}: {str(e)}"
