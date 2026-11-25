import pytest

from capauth.eval.harness import Harness
from capauth.keys import init_secrets


@pytest.fixture(scope="session")
def harness(tmp_path_factory):
    d = tmp_path_factory.mktemp("keys") / "secrets"
    init_secrets(d)
    return Harness(d, judge=lambda task, policy, call: "deny")
