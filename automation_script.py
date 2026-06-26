"""
Automation Script - Scheduled tasks with cron-like syntax and file watchers
"""
import os
import time
import re
from typing import Callable, List, Optional

class ScheduledTask:
    def __init__(self, cron: str, func: Callable, args: tuple = ()):
        self.cron_expr = cron
        self.func = func
        self.args = args
        self.running = False
        self.last_run = None
        
    def should_run(self) -> bool:
        """Check if task should run based on cron expression."""
        parts = self.cron_expr.split()
        if len(parts) != 5:
            raise ValueError("Invalid cron expression")
        minute, hour, day, month, dow = parts
        now = time.localtime()
        return (
            self._matches(minute, str(now.tm_min)) and
            self._matches(hour, str(now.tm_hour)) and
            self._matches(day, str(now.tm_mday)) and
            self._matches(month, str(now.tm_mon)) and
            self._matches(dow, str(now.tm_wday))
        )
    
    def _matches(self, pattern: str, value: str) -> bool:
        if pattern == '*':
            return True
        if '/' in pattern:
            base, interval = pattern.split('/')
            start = 0 if base == '*' else int(base)
            return int(value) >= start and (int(value) - start) % int(interval) == 0
        return value in pattern.replace('-', ',')
    
    def run(self):
        """Execute the scheduled function."""
        self.last_run = time.time()
        try:
            if self.args:
                self.func(*self.args)
            else:
                self.func()
        except Exception as e:
            print(f"Task error: {e}")
    
    def start(self, interval: int = 60):
        """Start the scheduler loop."""
        self.running = True
        while self.running:
            if self.should_run():
                self.run()
            time.sleep(interval)
    
    def stop(self):
        """Stop the scheduler."""
        self.running = False


class FileWatcher:
    def __init__(self, directory: str):
        self.directory = directory
        self.handlers: List[Callable] = []
        self.last_mtime = {}
        
    def on_change(self, handler: Callable[[str], None]):
        """Register a change handler."""
        self.handlers.append(handler)
        return self
    
    def _get_files(self) -> List[str]:
        files = []
        for root, _, names in os.walk(self.directory):
            for name in names:
                files.append(os.path.join(root, name))
        return files
    
    def start(self, interval: int = 5):
        """Start watching for changes."""
        while True:
            current_files = self._get_files()
            for f in current_files:
                mtime = os.path.getmtime(f)
                if f not in self.last_mtime or self.last_mtime[f] != mtime:
                    self.last_mtime[f] = mtime
                    for handler in self.handlers:
                        try:
                            handler(f)
                        except Exception as e:
                            print(f"Handler error: {e}")
            time.sleep(interval)


class RetryWithBackoff:
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        
    def execute(self, func: Callable, *args) -> any:
        """Execute function with exponential backoff."""
        for attempt in range(self.max_retries + 1):
            try:
                return func(*args)
            except Exception as e:
                if attempt == self.max_retries:
                    raise
                delay = self.base_delay * (2 ** attempt)
                print(f"Retry {attempt+1} in {delay}s: {e}")
                time.sleep(delay)

if __name__ == "__main__":
    print("Automation Script loaded")