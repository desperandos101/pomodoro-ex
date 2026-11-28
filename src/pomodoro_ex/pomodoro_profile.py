class PomodoroProfile:
    """
    Container for information about a current recording.
    """

    output_path = "output"

    def __init__(
            self,
            duration_work,
            duration_break,
            multiplier,
            interval,
            output_name,
            monitor
        ):
        self.duration = duration_work
        self.duration_break = duration_break
        self.multiplier = multiplier
        self.interval = interval
        self.output_name = output_name
        self.monitor = monitor

        self.fps = int(multiplier/interval)
        self.photo_count = int(duration_work/interval)
        self.thread_count = int(2/interval)
        self.bounding_box = (
            self.monitor.box.left,
            self.monitor.box.top,
            self.monitor.box.left + self.monitor.box.width,
            self.monitor.box.top + self.monitor.box.height
        )