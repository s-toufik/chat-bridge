import pytest

from chat.domain.exception.missing_credentials import MissingCredentials
from chat.domain.model.bearer_token import BearerToken


def test_reads_a_bearer_header_whatever_the_scheme_case() -> None:
    token = BearerToken.from_authorization("bearer abc.def")

    assert token.authorization == "Bearer abc.def"


@pytest.mark.parametrize("header", [None, "", "Basic abc", "Bearer ", "Bearer"])
def test_refuses_anything_but_a_bearer_token(header: str | None) -> None:
    with pytest.raises(MissingCredentials):
        BearerToken.from_authorization(header)


def test_never_shows_the_token() -> None:
    assert "secret" not in repr(BearerToken("secret"))
