from pathlib import Path

# AI Controller
path = Path("src/apexrush/ai/controller.py")
code = path.read_text(encoding="utf-8")

old = """        self.speed = 0.0
        self.finished = False
"""
new = """        self.speed = 0.0
        self.finished = False
        self.race_started = False
"""

assert code.count(old) == 1
code = code.replace(old, new)

old = """    def stop(self):
        self.finished = True
        self.speed = 0.0

    def update(self, task):

        if self.finished:
"""
new = """    def start_race(self):
        self.race_started = True

    def stop(self):
        self.finished = True
        self.speed = 0.0

    def update(self, task):

        if not self.race_started:
            self.speed = 0.0
            return task.cont

        if self.finished:
"""

assert code.count(old) == 1
code = code.replace(old, new)
path.write_text(code, encoding="utf-8")


# Player Controls
path = Path("src/apexrush/input/controls.py")
code = path.read_text(encoding="utf-8")

old = """        self.speed = 0.0
        self.finished = False
"""
new = """        self.speed = 0.0
        self.finished = False
        self.race_started = False
"""

assert code.count(old) == 1
code = code.replace(old, new)

old = """    def set_key(self, key, value):
        if not self.finished:
            self.keys[key] = value
"""
new = """    def start_race(self):
        self.race_started = True

    def set_key(self, key, value):
        if self.race_started and not self.finished:
            self.keys[key] = value
"""

assert code.count(old) == 1
code = code.replace(old, new)

old = """    def update(self, task):

        if self.finished:
"""
new = """    def update(self, task):

        if not self.race_started:
            self.speed = 0.0
            return task.cont

        if self.finished:
"""

assert code.count(old) == 1
code = code.replace(old, new)
path.write_text(code, encoding="utf-8")

print("Player and AI race-start gates added successfully!")
