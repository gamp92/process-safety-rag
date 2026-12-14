import pytest

from process_safety_rag import main


def test_main_without_command_shows_usage(capsys):
    with pytest.raises(SystemExit):
        main([])
    assert "usage: psr" in capsys.readouterr().err
