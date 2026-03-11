import time
import yaml

from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict, Optional

from config import settings


@dataclass
class Task:
    id: str
    name: str
    category: str
    description: str
    connection_info: Optional[str] = None
    files: List[str] = None  # type: ignore
    attribution: Optional[str] = None


class TaskParser:
    def __init__(self, tasks_dir: str):
        self.tasks_dir = Path(tasks_dir)
        self._cache: Dict[str, Task] = {}
        self._last_update: float = 0

    def _should_update_cache(self) -> bool:
        return (time.time() - self._last_update) > settings.cache_ttl_seconds

    def _update_cache(self):
        new_cache = {}
        if not self.tasks_dir.exists() or not self.tasks_dir.is_dir():
            print(f"Directory {self.tasks_dir} does not exist.")
            self._cache = new_cache
            self._last_update = time.time()
            return

        for task_dir in self.tasks_dir.iterdir():
            if not task_dir.is_dir():
                continue

            challenge_yml = task_dir / "challenge.yml"
            if not challenge_yml.exists():
                continue

            try:
                with open(challenge_yml, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)

                if not data:
                    continue

                state = data.get('state', 'visible')
                if state == 'hidden':
                    continue

                task_id = task_dir.name

                # Get files, prefix with task_id to make them accessible via tasks_dir/task_id/...
                files = data.get('files', [])
                if not files:
                    files = []

                task = Task(
                    id=task_id,
                    name=data.get('name', task_id),
                    category=data.get('category', 'misc'),
                    description=data.get('description', 'No description').strip(),
                    connection_info=data.get('connection_info'),
                    files=files,
                    attribution=data.get('attribution')
                )
                new_cache[task_id] = task
            except Exception as e:
                print(f"Error parsing {challenge_yml}: {e}")

        self._cache = new_cache
        self._last_update = time.time()

    def get_all_tasks(self) -> List[Task]:
        if self._should_update_cache():
            self._update_cache()
        return list(self._cache.values())

    def get_task(self, task_id: str) -> Optional[Task]:
        if self._should_update_cache():
            self._update_cache()
        return self._cache.get(task_id)

    def get_tasks_by_category(self) -> Dict[str, List[Task]]:
        tasks = self.get_all_tasks()
        result = {}
        for task in tasks:
            if task.category not in result:
                result[task.category] = []
            result[task.category].append(task)
        return result


parser = TaskParser(settings.tasks_dir)
