"""
All tasks the eval harness sweeps over. To add a new task: create a file in
this package implementing the Task interface (see tasks/base.py), then add
one line here.
"""

from tasks.email_task import EmailTask
from tasks.search_task import SearchTask

TASKS = [
    EmailTask(),
    SearchTask(),
]
