class LogLoader:

    def load_file(self, file_path):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            return [line.rstrip("\n") for line in file]