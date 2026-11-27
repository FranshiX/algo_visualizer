import time

TICK_MS = 16


class Player:
    def __init__(self, widget, on_progress, on_commit, on_finish, step_delay=0.4):
        self.widget = widget
        self.on_progress = on_progress
        self.on_commit = on_commit
        self.on_finish = on_finish
        self.step_delay = step_delay
        self.events = []
        self.index = 0
        self.progress = 0.0
        self.running = False
        self.job = None
        self.last_time = 0.0

    def load(self, events):
        self.stop()
        self.events = events
        self.index = 0
        self.progress = 0.0

    def active(self):
        return self.index < len(self.events)

    def start(self):
        if self.running:
            return
        if not self.active():
            return
        self.running = True
        self.last_time = time.monotonic()
        self.job = self.widget.after(TICK_MS, self.tick)

    def pause(self):
        self.stop()

    def resume(self):
        self.start()

    def stop(self):
        self.running = False
        if self.job is not None:
            self.widget.after_cancel(self.job)
            self.job = None

    def step(self):
        if self.running:
            return
        if not self.active():
            return
        finished = self.commit_current()
        if finished:
            self.on_finish()

    def commit_current(self):
        event = self.events[self.index]
        self.on_commit(event)
        self.index = self.index + 1
        self.progress = 0.0
        if self.index >= len(self.events):
            return True
        return False

    def tick(self):
        self.job = None
        if not self.running:
            return

        now = time.monotonic()
        self.progress = self.progress + (now - self.last_time) / self.step_delay
        self.last_time = now

        if self.progress >= 1:
            finished = self.commit_current()
            if finished:
                self.running = False
                self.on_finish()
                return
        else:
            self.on_progress(self.events[self.index], self.progress)

        self.job = self.widget.after(TICK_MS, self.tick)