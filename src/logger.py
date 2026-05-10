import datetime

class ExecutionLogger:
    def __init__(self):
        self.logs = []

    def log(self, message, level="INFO"):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] [{level}] {message}"
        self.logs.append(formatted_message)
        print(formatted_message) # Optional console output

    def error(self, message):
        self.log(message, "ERROR")

    def success(self, message):
        self.log(message, "SUCCESS")

    def get_logs(self):
        return "\n".join(self.logs)

    def clear(self):
        self.logs = []

# Global logger instance
logger = ExecutionLogger()
