from process_safety_rag import main


def test_smoke():
    assert 1 + 1 == 2

def test_main(capsys):
    main()
    captured = capsys.readouterr()
    assert "process-safety-rag" in captured.out


