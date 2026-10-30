import sandbox_test


def test_the_package_imports() -> None:
    assert sandbox_test.__doc__


def test_greet() -> None:
    assert sandbox_test.greet("World") == "Hello, World!"


def test_farewell() -> None:
    assert sandbox_test.farewell("World") == "Goodbye, World!"


def test_i_will_be_back() -> None:
    assert sandbox_test.i_will_be_back() == "I'll be back"
