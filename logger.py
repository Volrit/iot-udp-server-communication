from datetime import datetime, timezone


def timestamp():
    now = datetime.now(timezone.utc)

    return now.strftime("%Y-%m-%dT%H:%M:%S" + f".{now.microsecond // 1000:03d}Z")

class Logger:
    def __init__(self, path):
        try:
            self.file = open(path, 'a')
        except OSError as e:
            print(f"Cannot open log file '{path}': {e}")
            raise SystemExit(1) # Program will stop

        self.console = False

    def log(self, message_type, level, source, message):
        line = f"{timestamp()} | {message_type} | {level} | {source} | {message}"

        try:
            self.file.write(line + "\n")
            self.file.flush()
        except OSError:
            pass

        if self.console:
            print(line)

    def toggle_console(self, mode, src):
        if self.console == mode:
            return f"Console logging is already {'enabled' if mode else 'disabled'}"
        else:
            self.console = mode
            self.log("SYSTEM", "INFO", src, f"CONSOLE LOGGING {'ENABLED' if mode else 'DISABLED'}")
        return f"Console logging {'enabled' if mode else 'disabled'}"
