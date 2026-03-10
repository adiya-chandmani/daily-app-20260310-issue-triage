from issue_triage.core import analyze_issues, suggest_labels


def test_label_suggestions_basic():
    payload = [{"id": 1, "title": "Bug: crash on launch", "body": "Traceback..."}]
    report = analyze_issues(payload)
    labels = report["label_suggestions"][0]["labels"]
    assert "bug" in labels


def test_duplicates_detected():
    payload = [
        {"id": 1, "title": "App crashes on startup", "body": "macOS 15"},
        {"id": 2, "title": "Crash at startup", "body": "Happens on macOS"},
        {"id": 3, "title": "Docs typo", "body": "README has a typo"},
    ]
    report = analyze_issues(payload, threshold=0.2, top_k=10)
    pairs = report["duplicate_suggestions"]
    assert any(p["a"]["id"] != p["b"]["id"] for p in pairs)


def test_suggest_labels_question():
    from issue_triage.core import Issue

    issue = Issue(idx=0, issue_id="x", title="Question: how do I run this?", body="help")
    labs = suggest_labels(issue)
    assert "question" in labs
