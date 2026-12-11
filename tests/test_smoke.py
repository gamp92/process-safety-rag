from process_safety_rag import main


def test_main(capsys):
    main()
    captured = capsys.readouterr()
    assert "process-safety-rag" in captured.out
