def identify_error(message):
    if "NameError" in message:
        return "Variable problem"

    elif "TypeError" in message:
        return "Data type problem"

    elif "SyntaxError" in message:
        return "Code syntax problem"

    else:
        return "Unknown error"