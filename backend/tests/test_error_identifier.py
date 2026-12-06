from backend.services.error_identifier import identify_error


def test_identify_name_error():
    assert identify_error("NameError: x") == "Variable problem"


def test_identify_type_error():
    assert identify_error("TypeError: x") == "Data type problem"


def test_identify_syntax_error():
    assert identify_error("SyntaxError: x") == "Code syntax problem"


def test_identify_unknown_error():
    assert identify_error("File not found") == "Unknown error"
