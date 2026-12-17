package main

import (
	"fmt"
	"io"
	"path/filepath"
	"strings"
)

// statusReport is the machine answer of upgrade status --json.
type statusReport struct {
	Version      string          `json:"version"`
	VersionKnown bool            `json:"version_known"`
	Supply       string          `json:"supply"`
	Drift        string          `json:"drift"`
	DriftSkills  []string        `json:"drift_skills,omitempty"`
	Target       string          `json:"target,omitempty"`
	Packages     []statusPackage `json:"packages"`
	Unfinished   string          `json:"unfinished_run,omitempty"`
}

type statusPackage struct {
	ID      string `json:"id"`
	Verdict string `json:"verdict"`
	Reason  string `json:"reason,omitempty"`
}

// buildStatus collects the consumer state: version from the stamp or
// unknown, the supply channel, the drift or “not computable”, the packages
// with their predicate verdicts and the unfinished run.
func buildStatus(root, consumer string) (statusReport, error) {
	report := statusReport{Version: "неизвестна", Supply: "неизвестна"}
	stamp, err := readStamp(consumer)
	if err != nil {
		return report, err
	}
	if stamp != nil {
		report.Version = stamp.Version
		report.VersionKnown = parseStampVersion(stamp.Version).known &&
			strings.TrimSpace(stamp.Version) != "unknown"
		report.Supply = fmt.Sprintf("канал %s, раскладка %s", stamp.Channel, stamp.Layout)
	}
	ledger, err := ReadLedger(root)
	if err != nil {
		return report, err
	}
	if target, err := ledger.Target(); err == nil {
		report.Target = target
	}
	if stamp == nil {
		report.Drift = "не вычислим"
	} else {
		drifted, err := driftSkills(root, consumer)
		if err != nil {
			return report, err
		}
		report.DriftSkills = drifted
		if len(drifted) == 0 {
			report.Drift = "нет"
		} else {
			report.Drift = fmt.Sprintf("%s: %s",
				skillsCount(len(drifted)), strings.Join(drifted, ", "))
		}
	}
	verdicts, err := packageVerdicts(root, consumer, ledger)
	if err != nil {
		return report, err
	}
	for _, verdict := range verdicts {
		report.Packages = append(report.Packages, statusPackage{
			ID: verdict.ID, Verdict: verdict.Verdict, Reason: verdict.Reason})
	}
	journal, err := readJournal(consumer)
	if err != nil {
		return report, err
	}
	if journal != nil && !journal.Finished {
		report.Unfinished = unfinishedText(journal)
	}
	return report, nil
}

// unfinishedText names the pause of an unfinished run.
func unfinishedText(journal *Journal) string {
	if journal.Pause == nil {
		return fmt.Sprintf("цель %s, шагов %d", journal.Target, len(journal.Steps))
	}
	return fmt.Sprintf("%s на пакете %s, шаг %d: %s",
		journal.Pause.Kind, journal.Pause.Package, journal.Pause.Index,
		firstLine(journal.Pause.Text))
}

// printStatus writes the human answer of upgrade status.
func printStatus(stdout io.Writer, report statusReport) {
	fmt.Fprintf(stdout, "версия: %s\n", report.Version)
	fmt.Fprintf(stdout, "поставка: %s\n", report.Supply)
	fmt.Fprintf(stdout, "дрейф: %s\n", report.Drift)
	if report.Target != "" {
		fmt.Fprintf(stdout, "цель: %s\n", report.Target)
	}
	for _, pkg := range report.Packages {
		line := fmt.Sprintf("пакет %s: %s", pkg.ID, pkg.Verdict)
		if pkg.Reason != "" {
			line += " — " + pkg.Reason
		}
		fmt.Fprintln(stdout, line)
	}
	if report.Unfinished != "" {
		fmt.Fprintf(stdout, "незавершённый прогон: %s\n", report.Unfinished)
	}
}

// planStep is one line of upgrade plan: a step or a skipped package.
type planStep struct {
	Kind    string `json:"kind"`
	Package string `json:"package"`
	Type    string `json:"type,omitempty"`
	Payload string `json:"payload,omitempty"`
	Expect  string `json:"expect,omitempty"`
	Reason  string `json:"reason,omitempty"`
}

// planReport is the machine answer of upgrade plan --json.
type planReport struct {
	Target string     `json:"target"`
	Steps  []planStep `json:"steps"`
}

// buildPlan lists the delivery steps and then the steps of the ledger records;
// a package whose predicates are false appears as a skip line with its reason.
func buildPlan(root, consumer string, ledger *Ledger) (planReport, error) {
	target, err := ledger.Target()
	if err != nil {
		return planReport{}, err
	}
	report := planReport{Target: target}
	drift, err := driftedInstalled(root, consumer)
	if err != nil {
		return report, err
	}
	channel, err := supplyChannel(root, consumer)
	if err != nil {
		return report, err
	}
	supply, err := supplySteps(root, consumer, drift, channel)
	if err != nil {
		return report, err
	}
	for _, step := range supply {
		report.Steps = append(report.Steps, planStep{
			Kind:    "step",
			Package: supplyPackage,
			Type:    step.Type,
			Payload: step.Payload,
			Expect:  step.Expect,
		})
	}
	verdicts, err := packageVerdicts(root, consumer, ledger)
	if err != nil {
		return report, err
	}
	for _, verdict := range verdicts {
		if verdict.Verdict != "applicable" {
			report.Steps = append(report.Steps, planStep{
				Kind: verdict.Verdict, Package: verdict.ID, Reason: verdict.Reason})
			continue
		}
		for _, step := range verdict.Manifest.Steps {
			report.Steps = append(report.Steps, planStep{
				Kind:    "step",
				Package: verdict.ID,
				Type:    step.Type,
				Payload: step.Payload,
				Expect:  step.Expect,
			})
		}
	}
	return report, nil
}

// printPlan writes the human answer of upgrade plan.
func printPlan(stdout io.Writer, report planReport) {
	fmt.Fprintf(stdout, "цель: %s\n", report.Target)
	for _, step := range report.Steps {
		switch step.Kind {
		case "step":
			fmt.Fprintf(stdout, "%s: %s %s — %s\n",
				step.Package, step.Type, firstLine(step.Payload), step.Expect)
		default:
			fmt.Fprintf(stdout, "%s: %s — %s\n", step.Kind, step.Package, step.Reason)
		}
	}
}

// absConsumer resolves the consumer path.
func absConsumer(path string) (string, error) {
	return filepath.Abs(path)
}
