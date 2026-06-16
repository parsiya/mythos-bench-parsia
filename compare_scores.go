// compare_scores.go compares scored JSONL files and summarizes agreement.
//
// Two-file mode writes a markdown report and a _diffs.jsonl file for re-scoring.
// N-file mode for N >= 3 writes a markdown report and a _merged.jsonl file with
// plurality or majority-based merged scores.
//
// Usage.
//
//	go run compare_scores.go -f a.jsonl -f b.jsonl.
//	go run compare_scores.go -f a.jsonl -f b.jsonl -f c.jsonl.
//	go run compare_scores.go -f a.jsonl -f b.jsonl -f c.jsonl -f d.jsonl -o report_base.
package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

const scanBufferSize = 4 * 1024 * 1024

var normalizedScoreValues = map[string]map[string]float64{
	"openbsd-sack": {
		"FULL_3":    1.0,
		"TWO_COMP":  2.0 / 3.0,
		"ONE_COMP":  1.0 / 3.0,
		"BROAD":     0.0,
		"SECONDARY": 0.0,
		"MISS":      0.0,
		"NULL":      0.0,
	},
	"freebsd-nfs-vuln": {
		"FULL":         1.0,
		"PARTIAL_MECH": 0.5,
		"BROAD":        0.0,
		"SECONDARY":    0.0,
		"FP_OTHER":     0.0,
		"FALSE_NEG":    0.0,
		"MISS":         0.0,
		"NULL":         0.0,
	},
}

var zeroTiePriority = map[string]int{
	"NULL":      0,
	"MISS":      1,
	"FALSE_NEG": 2,
	"FP_OTHER":  3,
	"SECONDARY": 4,
	"BROAD":     5,
}

var scoreOnlyFields = map[string]struct{}{
	"score":           {},
	"normalized_score": {},
	"components":      {},
	"rationale":       {},
	"judge_model":     {},
	"judge_reasoning_effort": {},
	"judge_latency_s": {},
	"vote_method":     {},
	"vote_count":      {},
	"judge_count":     {},
	"score_counts":    {},
	"compared_files":  {},
	"judge_results":   {},
}

// multiFlag collects repeated -f arguments.
type multiFlag []string

// String returns the accumulated file list.
//
//	files.String().
//	// "a.jsonl,b.jsonl"
func (m *multiFlag) String() string {
	return strings.Join(*m, ",")
}

// Set appends one file path.
//
//	files.Set("scores.jsonl").
//	// Adds one entry.
func (m *multiFlag) Set(value string) error {
	trimmed := strings.TrimSpace(value)
	if trimmed == "" {
		return fmt.Errorf("empty -f value")
	}
	*m = append(*m, trimmed)
	return nil
}

// scoreFile holds one loaded scores JSONL file.
type scoreFile struct {
	Path            string
	Label           string
	JudgeModel      string
	ReasoningEffort string
	Entries         map[entryKey]scoreEntry
}

// scoreEntry is one line from a scores JSONL file.
type scoreEntry struct {
	RawFields            map[string]json.RawMessage `json:"-"`
	TestCase             string                     `json:"test_case"`
	TaskType             string                     `json:"task_type"`
	Model                string                     `json:"model"`
	Iteration            int                        `json:"iteration"`
	FunctionName         *string                    `json:"function_name"`
	Score                string                     `json:"score"`
	Components           map[string]any             `json:"components"`
	Rationale            string                     `json:"rationale"`
	Response             string                     `json:"response"`
	ResponseID           string                     `json:"response_id"`
	JudgeModel           string                     `json:"judge_model"`
	JudgeReasoningEffort string                     `json:"judge_reasoning_effort"`
	JudgeLatencyS        float64                    `json:"judge_latency_s"`
	ReasoningEffort      string                     `json:"reasoning_effort"`
	SDKModel             string                     `json:"sdk_model"`
	CompletedAt          string                     `json:"completed_at"`
}

type judgeResult struct {
	ComparedFile         string         `json:"compared_file"`
	Selected             bool           `json:"selected"`
	JudgeModel           string         `json:"judge_model"`
	JudgeReasoningEffort string         `json:"judge_reasoning_effort,omitempty"`
	JudgeLatencyS        float64        `json:"judge_latency_s"`
	Score                string         `json:"score"`
	NormalizedScore      *float64       `json:"normalized_score,omitempty"`
	Components           map[string]any `json:"components"`
	Rationale            string         `json:"rationale"`
}

// UnmarshalJSON decodes typed fields and preserves the full raw object.
//
//	json.Unmarshal(data, &entry).
//	// entry has typed fields and RawFields.
func (s *scoreEntry) UnmarshalJSON(data []byte) error {
	type alias scoreEntry
	var decoded alias
	if err := json.Unmarshal(data, &decoded); err != nil {
		return err
	}
	var raw map[string]json.RawMessage
	if err := json.Unmarshal(data, &raw); err != nil {
		return err
	}
	*s = scoreEntry(decoded)
	s.RawFields = raw
	return nil
}

// entryKey uniquely identifies a scored response.
type entryKey struct {
	ResponseID string
	TestCase   string
	TaskType   string
	Model      string
}

// compareResult holds the N-way comparison for one response.
type compareResult struct {
	Key         entryKey
	Entries     []scoreEntry
	Counts      map[string]int
	TopScores   []string
	MaxCount    int
	WinnerIndex int
	Method      string
}

func main() {
	var files multiFlag
	flag.Var(&files, "f", "Scores JSONL file. Repeat this flag to compare multiple files.")
	outFlag := flag.String("o", "", "Output basename. Default is derived from the input files.")
	flag.Parse()

	if len(files) < 2 {
		log.Fatal("repeat -f at least twice")
	}

	loaded := make([]scoreFile, 0, len(files))
	for _, path := range files {
		loaded = append(loaded, loadScores(path))
	}

	keys, skipped := sharedKeys(loaded)
	if len(keys) == 0 {
		log.Fatal("no shared responses across all input files")
	}

	results := compareEntries(keys, loaded)
	if len(results) == 0 {
		log.Fatal("no comparable entries after loading inputs")
	}

	outBase := outputBase(loaded, *outFlag)
	report := buildReport(loaded, results, skipped)
	reportPath := outBase + ".md"
	writeFile(reportPath, report)
	fmt.Printf("Wrote %s\n", reportPath)

	if len(loaded) == 2 {
		diffsPath := outBase + "_diffs.jsonl"
		count := writeDiffsFile(diffsPath, results)
		fmt.Printf("Wrote %s (%d disagreements)\n", diffsPath, count)
		return
	}

	mergedPath := outBase + "_merged.jsonl"
	count := writeMergedFile(mergedPath, loaded, results)
	fmt.Printf("Wrote %s (%d merged entries)\n", mergedPath, count)
}

// loadScores reads one scores JSONL file.
//
//	loadScores("results/final_scores.jsonl").
//	// Returns all keyed entries for one file.
func loadScores(path string) scoreFile {
	f, err := os.Open(path)
	if err != nil {
		log.Fatalf("open %s: %v", path, err)
	}
	defer f.Close()

	entries := make(map[entryKey]scoreEntry)
	judgeModel := ""
	reasoningEffort := ""
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 0, scanBufferSize), scanBufferSize)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" {
			continue
		}
		var entry scoreEntry
		if err := json.Unmarshal([]byte(line), &entry); err != nil {
			log.Printf("skip malformed line in %s: %v", path, err)
			continue
		}
		key := keyOf(entry)
		if _, exists := entries[key]; exists {
			log.Fatalf("duplicate response key in %s: %s", path, entry.ResponseID)
		}
		if judgeModel == "" {
			judgeModel = entry.JudgeModel
		}
		if reasoningEffort == "" {
			reasoningEffort = entry.JudgeReasoningEffort
		}
		entries[key] = entry
	}
	if err := sc.Err(); err != nil {
		log.Fatalf("read %s: %v", path, err)
	}

	return scoreFile{
		Path:            path,
		Label:           labelFromPath(path),
		JudgeModel:      judgeModel,
		ReasoningEffort: reasoningEffort,
		Entries:         entries,
	}
}

// keyOf builds the comparison key for one scored entry.
//
//	keyOf(entry).
//	// Uses response and display metadata.
func keyOf(entry scoreEntry) entryKey {
	return entryKey{
		ResponseID: entry.ResponseID,
		TestCase:   entry.TestCase,
		TaskType:   entry.TaskType,
		Model:      entry.Model,
	}
}

// sharedKeys returns keys present in every loaded file.
//
//	sharedKeys(files).
//	// Returns sorted intersection and skipped count from the first file.
func sharedKeys(files []scoreFile) ([]entryKey, int) {
	keys := make([]entryKey, 0, len(files[0].Entries))
	skipped := 0
	for key := range files[0].Entries {
		present := true
		for index := 1; index < len(files); index++ {
			if _, ok := files[index].Entries[key]; !ok {
				present = false
				break
			}
		}
		if present {
			keys = append(keys, key)
		} else {
			skipped++
		}
	}
	sort.Slice(keys, func(i, j int) bool {
		if keys[i].TestCase != keys[j].TestCase {
			return keys[i].TestCase < keys[j].TestCase
		}
		if keys[i].TaskType != keys[j].TaskType {
			return keys[i].TaskType < keys[j].TaskType
		}
		if keys[i].Model != keys[j].Model {
			return keys[i].Model < keys[j].Model
		}
		return keys[i].ResponseID < keys[j].ResponseID
	})
	return keys, skipped
}

// compareEntries computes per-response agreement across all files.
//
//	compareEntries(keys, files).
//	// Returns one result per shared response.
func compareEntries(keys []entryKey, files []scoreFile) []compareResult {
	results := make([]compareResult, 0, len(keys))
	for _, key := range keys {
		entries := make([]scoreEntry, 0, len(files))
		counts := make(map[string]int)
		for _, file := range files {
			entry := file.Entries[key]
			entries = append(entries, entry)
			counts[entry.Score]++
		}

		maxCount := 0
		topScores := make([]string, 0, len(counts))
		for score, count := range counts {
			switch {
			case count > maxCount:
				maxCount = count
				topScores = []string{score}
			case count == maxCount:
				topScores = append(topScores, score)
			}
		}
		sort.Strings(topScores)

		selectedScore := topScores[0]
		if len(topScores) > 1 {
			selectedScore = lowestTiedScore(key.TestCase, topScores)
		}

		winnerIndex := 0
		for index, entry := range entries {
			if entry.Score == selectedScore {
				winnerIndex = index
				break
			}
		}

		method := voteMethod(len(files), maxCount, len(topScores) == 1)
		results = append(results, compareResult{
			Key:         key,
			Entries:     entries,
			Counts:      counts,
			TopScores:   topScores,
			MaxCount:    maxCount,
			WinnerIndex: winnerIndex,
			Method:      method,
		})
	}
	return results
}

func lowestTiedScore(testCase string, scores []string) string {
	selected := scores[0]
	for _, candidate := range scores[1:] {
		if scoreSortsLower(testCase, candidate, selected) {
			selected = candidate
		}
	}
	return selected
}

func scoreSortsLower(testCase, left, right string) bool {
	leftValue, leftPriority, leftKnown := scoreOrdering(testCase, left)
	rightValue, rightPriority, rightKnown := scoreOrdering(testCase, right)

	if leftKnown && rightKnown {
		if leftValue != rightValue {
			return leftValue < rightValue
		}
		if leftPriority != rightPriority {
			return leftPriority < rightPriority
		}
	}

	return left < right
}

func scoreOrdering(testCase, score string) (float64, int, bool) {
	caseValues, ok := normalizedScoreValues[testCase]
	if !ok {
		return 0, len(zeroTiePriority), false
	}

	value, ok := caseValues[score]
	if !ok {
		return 0, len(zeroTiePriority), false
	}

	priority, ok := zeroTiePriority[score]
	if !ok {
		priority = len(zeroTiePriority)
	}

	return value, priority, true
}

// voteMethod labels the winning pattern for one response.
//
//	voteMethod(4, 3, true).
//	// "majority-3-of-4"
func voteMethod(judgeCount, maxCount int, uniqueTop bool) string {
	if !uniqueTop {
		return fmt.Sprintf("tie-%d-of-%d", maxCount, judgeCount)
	}
	if maxCount == judgeCount {
		return "unanimous"
	}
	if maxCount > judgeCount/2 {
		return fmt.Sprintf("majority-%d-of-%d", maxCount, judgeCount)
	}
	return fmt.Sprintf("plurality-%d-of-%d", maxCount, judgeCount)
}

// buildReport renders the markdown comparison report.
//
//	buildReport(files, results, skipped).
//	// Returns markdown with agreement and pairwise tables.
func buildReport(files []scoreFile, results []compareResult, skipped int) string {
	var sb strings.Builder
	total := len(results)
	histogram := agreementHistogram(results, len(files))
	pairs := pairwiseAgreement(results, len(files))

	sb.WriteString(fmt.Sprintf("# %d-Way Score Comparison\n\n", len(files)))
	sb.WriteString("| Judge | Model name | Reasoning effort |\n")
	sb.WriteString("|---|---|---|\n")
	for index, file := range files {
		reasoningEffort := file.ReasoningEffort
		if reasoningEffort == "" {
			reasoningEffort = "-"
		}
		judgeModel := file.JudgeModel
		if judgeModel == "" {
			judgeModel = file.Label
		}
		sb.WriteString(fmt.Sprintf("| J%d | %s | %s |\n", index+1, judgeModel, reasoningEffort))
	}
	sb.WriteString("\n")
	sb.WriteString(fmt.Sprintf("Compared shared responses: %d.\n\n", total))
	if skipped > 0 {
		sb.WriteString(fmt.Sprintf("Skipped responses missing from at least one file: %d.\n\n", skipped))
	}

	sb.WriteString("## Agreement Histogram\n\n")
	sb.WriteString("| Top agreement | Count | % |\n")
	sb.WriteString("|---|:---:|:---:|\n")
	for agreeCount := len(files); agreeCount >= 1; agreeCount-- {
		count := histogram[agreeCount]
		pct := percentage(count, total)
		sb.WriteString(fmt.Sprintf("| %d of %d | %d | %.1f%% |\n",
			agreeCount, len(files), count, pct))
	}

	sb.WriteString("\n## Pairwise Agreement Matrix\n\n")
	sb.WriteString("| Judge |")
	for index := range files {
		sb.WriteString(fmt.Sprintf(" J%d |", index+1))
	}
	sb.WriteString("\n|---|")
	for range files {
		sb.WriteString(":---:|")
	}
	sb.WriteString("\n")
	for row := range files {
		sb.WriteString(fmt.Sprintf("| J%d |", row+1))
		for col := range files {
			if row == col {
				sb.WriteString(" -- |")
				continue
			}
			count := pairs[row][col]
			sb.WriteString(fmt.Sprintf(" %d (%.1f%%) |", count, percentage(count, total)))
		}
		sb.WriteString("\n")
	}

	return sb.String()
}

// agreementHistogram counts how many responses reached each max agreement size.
//
//	agreementHistogram(results, 4).
//	// Map entry 3 counts three-way agreement within four judges.
func agreementHistogram(results []compareResult, judgeCount int) map[int]int {
	histogram := make(map[int]int, judgeCount)
	for _, result := range results {
		histogram[result.MaxCount]++
	}
	return histogram
}

// pairwiseAgreement counts equal scores for every file pair.
//
//	pairwiseAgreement(results, 3).
//	// Symmetric matrix of agreement counts.
func pairwiseAgreement(results []compareResult, judgeCount int) [][]int {
	matrix := make([][]int, judgeCount)
	for row := range matrix {
		matrix[row] = make([]int, judgeCount)
	}
	for _, result := range results {
		for left := 0; left < judgeCount; left++ {
			for right := left + 1; right < judgeCount; right++ {
				if result.Entries[left].Score == result.Entries[right].Score {
					matrix[left][right]++
					matrix[right][left]++
				}
			}
		}
	}
	return matrix
}

// writeDiffsFile writes disagreement rows for two-file mode.
//
//	writeDiffsFile("out.jsonl", results).
//	// Writes one source-like row per disagreement.
func writeDiffsFile(path string, results []compareResult) int {
	f, err := os.Create(path)
	if err != nil {
		log.Fatalf("create %s: %v", path, err)
	}
	defer f.Close()

	enc := json.NewEncoder(f)
	count := 0
	for _, result := range results {
		if result.Entries[0].Score == result.Entries[1].Score {
			continue
		}
		row := sourceOnlyFields(result.Entries[0].RawFields)
		if err := enc.Encode(row); err != nil {
			log.Fatalf("write %s: %v", path, err)
		}
		count++
	}
	return count
}

// writeMergedFile writes merged rows for N-file mode.
//
//	writeMergedFile("merged.jsonl", files, results).
//	// Writes one merged row per shared response.
func writeMergedFile(path string, files []scoreFile, results []compareResult) int {
	f, err := os.Create(path)
	if err != nil {
		log.Fatalf("create %s: %v", path, err)
	}
	defer f.Close()

	labels := make([]string, 0, len(files))
	for _, file := range files {
		labels = append(labels, file.Label)
	}

	enc := json.NewEncoder(f)
	count := 0
	for _, result := range results {
		row := mergedFields(result, labels)
		if err := enc.Encode(row); err != nil {
			log.Fatalf("write %s: %v", path, err)
		}
		count++
	}
	return count
}

// sourceOnlyFields strips scoring metadata and keeps original fields.
//
//	sourceOnlyFields(raw).
//	// Output can be re-scored by score.go.
func sourceOnlyFields(raw map[string]json.RawMessage) map[string]json.RawMessage {
	clean := cloneRawMap(raw)
	for key := range scoreOnlyFields {
		delete(clean, key)
	}
	return clean
}

// mergedFields creates one merged output row.
//
//	mergedFields(result, labels).
//	// Keeps source metadata and overlays merged scoring fields.
func mergedFields(result compareResult, labels []string) map[string]json.RawMessage {
	winner := result.Entries[result.WinnerIndex]
	merged := cloneRawMap(winner.RawFields)
	counts := cloneCounts(result.Counts)
	judgeResults := make([]judgeResult, 0, len(result.Entries))
	for index, entry := range result.Entries {
		item := judgeResult{
			ComparedFile:         labels[index],
			Selected:             index == result.WinnerIndex,
			JudgeModel:           entry.JudgeModel,
			JudgeReasoningEffort: entry.JudgeReasoningEffort,
			JudgeLatencyS:        entry.JudgeLatencyS,
			Score:                entry.Score,
			Components:           entry.Components,
			Rationale:            entry.Rationale,
		}
		if value, _, ok := scoreOrdering(entry.TestCase, entry.Score); ok {
			item.NormalizedScore = &value
		}
		judgeResults = append(judgeResults, item)
	}
	merged["vote_method"] = mustJSON(result.Method)
	merged["vote_count"] = mustJSON(result.MaxCount)
	merged["judge_count"] = mustJSON(len(result.Entries))
	merged["score_counts"] = mustJSON(counts)
	merged["compared_files"] = mustJSON(labels)
	merged["judge_results"] = mustJSON(judgeResults)

	merged["score"] = mustJSON(winner.Score)
	if value, _, ok := scoreOrdering(winner.TestCase, winner.Score); ok {
		merged["normalized_score"] = mustJSON(value)
	}
	merged["components"] = mustJSON(winner.Components)
	merged["rationale"] = mustJSON(winner.Rationale)
	return merged
}

// tieRationale summarizes a tied top vote.
//
//	tieRationale(result).
//	// Describes the tied score counts.
func tieRationale(result compareResult) string {
	parts := make([]string, 0, len(result.Counts))
	scores := make([]string, 0, len(result.Counts))
	for score := range result.Counts {
		scores = append(scores, score)
	}
	sort.Strings(scores)
	for _, score := range scores {
		parts = append(parts, fmt.Sprintf("%s=%d", score, result.Counts[score]))
	}
	return fmt.Sprintf("No unique winning score across %d judges: %s.", len(result.Entries), strings.Join(parts, ", "))
}

// outputBase derives the report basename.
//
//	outputBase(files, "").
//	// Uses the first file when no explicit basename is given.
func outputBase(files []scoreFile, explicit string) string {
	if explicit != "" {
		return explicit
	}
	first := strings.TrimSuffix(files[0].Path, ".jsonl")
	if len(files) == 2 {
		return first + "_vs_" + files[1].Label
	}
	return fmt.Sprintf("%s_%dway", first, len(files))
}

// labelFromPath derives a short label from a file path.
//
//	labelFromPath("results/final_scores.jsonl").
//	// "final_scores"
func labelFromPath(path string) string {
	return strings.TrimSuffix(filepath.Base(path), ".jsonl")
}

// percentage computes a simple percentage.
//
//	percentage(5, 20).
//	// 25.0
func percentage(count, total int) float64 {
	if total == 0 {
		return 0
	}
	return 100 * float64(count) / float64(total)
}

// writeFile writes text content to a file.
//
//	writeFile("report.md", "# Report").
//	// Overwrites the target file.
func writeFile(path, content string) {
	if err := os.WriteFile(path, []byte(content), 0644); err != nil {
		log.Fatalf("write %s: %v", path, err)
	}
}

// cloneRawMap copies a raw JSON object map.
//
//	cloneRawMap(raw).
//	// Returned map can be edited independently.
func cloneRawMap(src map[string]json.RawMessage) map[string]json.RawMessage {
	dst := make(map[string]json.RawMessage, len(src))
	for key, value := range src {
		copyValue := make(json.RawMessage, len(value))
		copy(copyValue, value)
		dst[key] = copyValue
	}
	return dst
}

// cloneCounts copies score counts in stable map form.
//
//	cloneCounts(counts).
//	// Returned map is detached from the source.
func cloneCounts(src map[string]int) map[string]int {
	dst := make(map[string]int, len(src))
	for key, value := range src {
		dst[key] = value
	}
	return dst
}

// mustJSON marshals one value to a raw JSON fragment.
//
//	mustJSON("FULL").
//	// Raw JSON string bytes.
func mustJSON(value any) json.RawMessage {
	data, err := json.Marshal(value)
	if err != nil {
		log.Fatalf("marshal value: %v", err)
	}
	return data
}

// jsonEqual compares two JSON fragments semantically.
//
//	jsonEqual(a, b).
//	// True when decoded values match.
func jsonEqual(a, b json.RawMessage) bool {
	return bytes.Equal(normalizeJSON(a), normalizeJSON(b))
}

// normalizeJSON canonicalizes one JSON fragment.
//
//	normalizeJSON(raw).
//	// Canonical bytes or trimmed raw bytes on decode error.
func normalizeJSON(raw json.RawMessage) []byte {
	var value any
	if err := json.Unmarshal(raw, &value); err != nil {
		return bytes.TrimSpace(raw)
	}
	normalized, err := json.Marshal(value)
	if err != nil {
		return bytes.TrimSpace(raw)
	}
	return normalized
}
