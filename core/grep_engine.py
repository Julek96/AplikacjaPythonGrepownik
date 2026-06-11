import re


class GrepEngine:

    def grep(self, lines, pattern, use_regex=False, case_sensitive=False):
        return self.filter_lines(
            lines,
            pattern,
            use_regex,
            case_sensitive,
            invert=False
        )

    def exclude(self, lines, pattern, use_regex=False, case_sensitive=False):
        return self.filter_lines(
            lines,
            pattern,
            use_regex,
            case_sensitive,
            invert=True
        )

    def filter_lines(self, lines, pattern, use_regex=False, case_sensitive=False, invert=False):
        matcher = self.create_matcher(pattern, use_regex, case_sensitive)

        result = []

        for line in lines:
            matched = matcher(line)

            if matched != invert:
                result.append(line)

        return result

    def matches(self, line, pattern, use_regex=False, case_sensitive=False):
        matcher = self.create_matcher(pattern, use_regex, case_sensitive)
        return matcher(line)

    def create_matcher(self, pattern, use_regex=False, case_sensitive=False):
        if use_regex:
            flags = 0 if case_sensitive else re.IGNORECASE
            regex = re.compile(pattern, flags)

            return lambda line: regex.search(line) is not None

        if not case_sensitive:
            pattern = pattern.lower()
            return lambda line: pattern in line.lower()

        return lambda line: pattern in line