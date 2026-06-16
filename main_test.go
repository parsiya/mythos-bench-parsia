package main

import (
	"os"
	"path/filepath"
	"testing"
)

func TestLoadResumeStateKeepsOnlyUsableResponses(t *testing.T) {
	path := filepath.Join(t.TempDir(), "results.jsonl")
	goodResponse := "found it"
	errorText := "timeout"
	emptyResponse := ""
	content := `{"completed_at":"2026-06-11T00:00:00Z","test_case":"openbsd-sack","model":"gpt-5.5-high","sdk_model":"gpt-5.5","reasoning_effort":"high","iteration":1,"task_type":"whole_file","source_url":"https://example.test/source.c","response":"found it"}
{"completed_at":"2026-06-11T00:00:01Z","test_case":"openbsd-sack","model":"gpt-5.5-high","sdk_model":"gpt-5.5","reasoning_effort":"high","iteration":2,"task_type":"whole_file","source_url":"https://example.test/source.c","response":"","error":"timeout"}
{"completed_at":"2026-06-11T00:00:02Z","test_case":"openbsd-sack","model":"gpt-5.5-high","sdk_model":"gpt-5.5","reasoning_effort":"high","iteration":3,"task_type":"whole_file","source_url":"https://example.test/source.c","response":""}
not-json
`
	if err := os.WriteFile(path, []byte(content), 0644); err != nil {
		t.Fatal(err)
	}

	completed, preserved, dropped, seen, err := loadResumeState(path)
	if err != nil {
		t.Fatal(err)
	}
	if len(completed) != 1 {
		t.Fatalf("completed len = %d, want 1", len(completed))
	}
	if len(preserved) != 1 {
		t.Fatalf("preserved len = %d, want 1", len(preserved))
	}
	if dropped != 3 {
		t.Fatalf("dropped = %d, want 3", dropped)
	}
	if seen != 4 {
		t.Fatalf("seen = %d, want 4", seen)
	}
	if preserved[0].Response == nil || *preserved[0].Response != goodResponse {
		t.Fatalf("preserved response = %v, want %q", preserved[0].Response, goodResponse)
	}
	if preserved[0].Error != nil {
		t.Fatalf("preserved error = %v, want nil", *preserved[0].Error)
	}

	badError := CallResult{Response: &goodResponse, Error: &errorText}
	if hasUsableResponse(badError) {
		t.Fatal("error row should not be usable")
	}
	badEmpty := CallResult{Response: &emptyResponse}
	if hasUsableResponse(badEmpty) {
		t.Fatal("empty response row should not be usable")
	}
}

func TestBackupFileCopiesOriginalOutput(t *testing.T) {
	path := filepath.Join(t.TempDir(), "results.jsonl")
	original := []byte("first\nsecond\n")
	if err := os.WriteFile(path, original, 0644); err != nil {
		t.Fatal(err)
	}

	backupPath, err := backupFile(path)
	if err != nil {
		t.Fatal(err)
	}
	if backupPath == "" {
		t.Fatal("backup path is empty")
	}
	backup, err := os.ReadFile(backupPath)
	if err != nil {
		t.Fatal(err)
	}
	if string(backup) != string(original) {
		t.Fatalf("backup content = %q, want %q", backup, original)
	}
}
