from fournil_sandbox.e2e import E2E_MARKER


def test_given_the_e2e_module_when_reading_the_marker_then_it_is_set() -> None:
    # given: the e2e module

    # when
    marker = E2E_MARKER

    # then
    assert marker == "1797237416096"
