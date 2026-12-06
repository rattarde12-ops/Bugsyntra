import re


def parse_stack_trace(traceback_text):
    if not isinstance(traceback_text, str) or not traceback_text.strip():
        return {
            "locations": [],
            "error_type": "Unknown",
            "error_message": "No traceback provided"
        }

    location_pattern = r'File "(.+?)", line (\d+), in (.+)'
    locations = re.findall(location_pattern, traceback_text)

    error_type = "Unknown"
    error_message = traceback_text.strip().splitlines()[-1]

    if ":" in error_message:
        error_type = error_message.split(":")[0].strip()

    return {
        "locations": [
            {
                "file": file_path,
                "line": int(line_number),
                "function": function_name
            }
            for file_path, line_number, function_name in locations
        ],
        "error_type": error_type,
        "error_message": error_message
    }