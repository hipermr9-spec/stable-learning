# In this lesson we will be creating a background worker using the threading module to perform tasks without freezing the GUI:
import threading

class BackgroundWorker:
    def __init__(self, task, callback=None):
        self.task = task
        self.callback = callback
        self.thread = None

    def start(self):
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self.run)
            self.thread.start()

    def run(self):
        result = self.task()
        if self.callback:
            self.callback(result)

    def is_running(self):
        return self.thread is not None and self.thread.is_alive()
    
# Example usage:
import time

def long_running_task():
    time.sleep(5)  # Simulate a long task
    return "Task Completed!"

def on_task_complete(result):
    print(result)

# Create a background worker
worker = BackgroundWorker(long_running_task, on_task_complete)

# Start the worker
worker.start()