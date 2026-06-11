import json


class RawLogConverter:

    def convert_line(self, line):
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            return line.rstrip("\n")

        timestamp = data.get("But::PreciseDT", "")
        thread_no = str(data.get("But::ThreadNo", "")).zfill(3)
        priority = data.get("Priority", "")

        component = data.get("ComponentId", {})
        subsystem = component.get("SubsystemId", "")

        message = data.get("string", "")

        class0 = data.get("Class0", "")
        class1 = data.get("Class1", "")

        result = (
            f"{timestamp} "
            f"{thread_no} "
            f"{priority:<8} "
            f"{subsystem:<8}\t"
            f"\"{message}\""
        )

        data_parts = []

        if class0:
            data_parts.append(f'"Class0"=>"{class0}"')

        if class1:
            data_parts.append(f'"Class1"=>"{class1}"')

        if data_parts:
            result += f"    Data={{{', '.join(data_parts)}}}"

        return result

    def convert_file(self, input_path, output_path):
        with open(input_path, "r", encoding="utf-8", errors="ignore") as input_file, \
             open(output_path, "w", encoding="utf-8") as output_file:

            for line in input_file:
                converted_line = self.convert_line(line)
                output_file.write(converted_line + "\n")