# Automation Script

Python automation utility with scheduled tasks and file watchers:
- Run functions on a schedule (cron-like syntax)
- Watch directories for file changes
- Retry failed operations with exponential backoff
- Log events to file or stdout

## Usage

```python
from automation_script import ScheduledTask, FileWatcher

# Schedule a task
task = ScheduledTask(cron="*/5 * * * *", func=my_function)
task.start()

# Watch for file changes
watcher = FileWatcher("/path/to/dir")
watcher.on_change(my_callback)
watcher.start()
```

## Installation

No external dependencies - uses Python standard library.

---
Built as part of Python Developer freelance portfolio.