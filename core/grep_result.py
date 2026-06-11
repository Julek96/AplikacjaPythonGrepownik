class GrepResult:

    def __init__(
        self,
        name,
        pattern,
        line_indexes,
        source_name=None,
        operation="grep"
    ):
        self.name = name
        self.pattern = pattern
        self.line_indexes = line_indexes
        self.source_name = source_name
        self.operation = operation

    def line_count(self):
        return len(self.line_indexes)