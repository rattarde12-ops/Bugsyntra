ERROR_DATABASE = {
    "NameError": {
        "category": "Variable problem",
        "severity": "medium",
        "explanation": "A variable or name is not defined."
    },
    "TypeError": {
        "category": "Data type problem",
        "severity": "medium",
        "explanation": "An operation received an incompatible data type."
    },
    "SyntaxError": {
        "category": "Code syntax problem",
        "severity": "high",
        "explanation": "The Python code contains invalid syntax."
    },
    "ImportError": {
        "category": "Import problem",
        "severity": "medium",
        "explanation": "Python could not import a required component."
    },
    "IndexError": {
        "category": "List index problem",
        "severity": "medium",
        "explanation": "A sequence was accessed using an invalid index."
    },
    "KeyError": {
        "category": "Dictionary key problem",
        "severity": "medium",
        "explanation": "A requested dictionary key does not exist."
    },
    "AttributeError": {
        "category": "Attribute problem",
        "severity": "medium",
        "explanation": "An object does not have the requested attribute."
    },
    "ValueError": {
        "category": "Invalid value problem",
        "severity": "medium",
        "explanation": "A function received an inappropriate value."
    },
    "ZeroDivisionError": {
        "category": "Division problem",
        "severity": "high",
        "explanation": "A number was divided by zero."
    },
    "FileNotFoundError": {
        "category": "File access problem",
        "severity": "medium",
        "explanation": "The requested file could not be found."
    }
}


def analyze_failure(message):
    if not isinstance(message, str) or not message.strip():
        return {
            "error_type": "Unknown",
            "category": "Invalid input",
            "severity": "unknown",
            "message": "",
            "explanation": "Please provide a valid error message."
        }

    for error_type, details in ERROR_DATABASE.items():
        if error_type in message:
            return {
                "error_type": error_type,
                "category": details["category"],
                "severity": details["severity"],
                "message": message.strip(),
                "explanation": details["explanation"]
            }

    return {
        "error_type": "Unknown",
        "category": "Unknown error",
        "severity": "unknown",
        "message": message.strip(),
        "explanation": "The error type is not yet supported."
    }