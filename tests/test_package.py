import sandbox_test


def test_the_package_imports() -> None:
    assert sandbox_test.__doc__


def test_greet() -> None:
    assert sandbox_test.greet("World") == "Hello, World!"
