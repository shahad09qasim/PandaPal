"""The study plan: study blocks, breaks and the time that is left.

This class has no drawing code. It only keeps track of time and status,
and it can tell us which state the cat should be in.
"""


import math


class StudySession:
    """Splits the total study time into blocks with a break in between.

    Example: 3 hours total, 25 minutes of study, 5 minutes of rest
    gives 8 study blocks (seven of 25 minutes and a last one of 5 minutes)
    with a break between each two blocks.

    status can be:
      "ready"    - nothing started yet
      "studying" - a study block is running
      "overtime" - the block time is over but we did not press "finished"
      "resting"  - a break is running
      "waiting"  - the break is over but we did not go back to studying
      "finished" - all study blocks are done

    The cat is angry in "overtime" and in "waiting".
    """

    def __init__(self):
        self.reset()

    def reset(self):
        self.status = "ready"
        self.paused = False
        self.completed_blocks = 0
        self.focus_seconds = 0
        self.blocks = []            # length of each study block in seconds
        self.rest_seconds = 0
        self.break_activity = "sleep"   # "sleep", "play" or "mix"
        self.block_number = 0       # 1 for the first block, 2 for the next ...
        self.seconds_left = 0
        self.late_seconds = 0       # how long we are late (overtime or waiting)

    def start(self, study_minutes, rest_minutes, total_hours, break_activity):
        durations = (study_minutes * 60, rest_minutes * 60, total_hours * 3600)
        if any(not math.isfinite(value) or value < 1 for value in durations):
            raise ValueError("Each duration must be at least one second.")
        study_seconds, rest_seconds, total_seconds = map(int, durations)
        count, remainder = divmod(total_seconds, study_seconds)
        if count + bool(remainder) > 10000:
            raise ValueError("Choose a plan with at most 10,000 study blocks.")
        self.reset()
        self.rest_seconds = rest_seconds
        self.break_activity = break_activity
        self.blocks = [study_seconds] * count
        if remainder:
            self.blocks.append(remainder)
        self.begin_block(1)

    def begin_block(self, number):
        self.block_number = number
        self.seconds_left = self.blocks[number - 1]
        self.status = "studying"

    def tick(self, elapsed=1):
        """Advance by whole seconds, keeping any time beyond the deadline."""
        if self.paused or elapsed <= 0:
            return
        if self.status in ("studying", "overtime"):
            self.focus_seconds += elapsed
        if self.status in ("studying", "resting"):
            remaining = self.seconds_left - elapsed
            self.seconds_left = max(0, remaining)
            if remaining <= 0:
                self.late_seconds = -remaining
                self.status = "overtime" if self.status == "studying" else "waiting"
        elif self.status in ("overtime", "waiting"):
            self.late_seconds += elapsed

    def toggle_pause(self):
        if self.is_running():
            self.paused = not self.paused

    @property
    def progress(self):
        if self.status == "finished":
            return 100
        if self.status == "studying":
            duration = self.blocks[self.block_number - 1]
        elif self.status == "resting":
            duration = self.rest_seconds
        else:
            return 100 if self.status in ("overtime", "waiting") else 0
        return 100 * (duration - self.seconds_left) / duration

    def finish_block(self):
        """We finished the study block (in time or late). A break starts."""
        if not self.paused and self.status in ("studying", "overtime"):
            self.completed_blocks += 1
            if self.block_number == len(self.blocks):
                self.status = "finished"
            else:
                self.status = "resting"
                self.seconds_left = self.rest_seconds

    def resume(self):
        """We are ready to study again (during the break or when late)."""
        if not self.paused and self.status in ("resting", "waiting"):
            self.begin_block(self.block_number + 1)

    def is_running(self):
        return self.status in ("studying", "overtime", "resting", "waiting")

    def get_cat_state(self):
        """Which cat state matches the status?"""
        if self.status == "studying":
            return "study"
        if self.status == "resting":
            return self.get_break_state()
        if self.status == "overtime" or self.status == "waiting":
            return "angry"
        if self.status == "finished":
            return "happy"
        return "idle"

    def get_break_state(self):
        """What the cat does during the break."""
        if self.break_activity == "mix":
            # take turns: nap after block 1, play after block 2, ...
            if self.block_number % 2 == 1:
                return "sleep"
            return "play"
        return self.break_activity
