package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
)

const (
	exitOK   = 0
	exitStop = 2
	usage    = `usage: upgrade <status|plan|apply|verify> --consumer <path> [flags]

  status  version from the stamp, supply, drift, package verdicts, unfinished run
  plan    steps in ledger record order; a skipped package is a skip line
  apply   run the steps; --dry-run, --resume, --abort, --answer, --profile, --roles-check, --json
  verify  stamp, ledger and tree; --package <id>, --release, --json`
)

// findProducerRoot walks up from start to the producer checkout root, the
// directory carrying the version ledger upgrade/ledger.yaml.
func findProducerRoot(start string) (string, error) {
	dir, err := filepath.Abs(start)
	if err != nil {
		return "", err
	}
	for {
		ledger := filepath.Join(dir, "upgrade", "ledger.yaml")
		info, err := os.Stat(ledger)
		if err == nil {
			if info.IsDir() {
				return "", fmt.Errorf("проверка корня: %s — каталог", ledger)
			}
			return dir, nil
		}
		if !errors.Is(err, fs.ErrNotExist) {
			return "", err
		}
		parent := filepath.Dir(dir)
		if parent == dir {
			return "", fmt.Errorf(
				"не внутри чекаута продюсера: upgrade/ledger.yaml не найден от %s", start)
		}
		dir = parent
	}
}

func stop(stderr io.Writer, message string) int {
	fmt.Fprintf(stderr, "upgrade: %s\n", message)
	return exitStop
}

// run executes one CLI invocation. cwd is the working directory of the
// invocation; the producer root lookup starts there.
func run(args []string, cwd string, stdout, stderr io.Writer) int {
	if len(args) == 0 {
		return stop(stderr, usage)
	}
	switch args[0] {
	case "status":
		return runStatus(args[1:], cwd, stdout, stderr)
	case "plan":
		return runPlan(args[1:], cwd, stdout, stderr)
	case "apply":
		return runApplyCommand(args[1:], cwd, stdout, stderr)
	case "verify":
		return runVerify(args[1:], cwd, stdout, stderr)
	default:
		return stop(stderr, fmt.Sprintf("unknown command %q; %s", args[0], usage))
	}
}

// consumerFlag declares --consumer with the working directory as default.
func consumerFlag(flags *flag.FlagSet, cwd string) *string {
	return flags.String("consumer", cwd, "consumer project path")
}

func runStatus(args []string, cwd string, stdout, stderr io.Writer) int {
	flags := flag.NewFlagSet("status", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	consumer := consumerFlag(flags, cwd)
	asJSON := flags.Bool("json", false, "machine answer")
	if err := flags.Parse(args); err != nil {
		return stop(stderr, fmt.Sprintf("status: %v; %s", err, usage))
	}
	if flags.NArg() != 0 {
		return stop(stderr, fmt.Sprintf("status: unexpected argument %q", flags.Arg(0)))
	}
	root, err := findProducerRoot(cwd)
	if err != nil {
		return stop(stderr, err.Error())
	}
	resolved, err := absConsumer(*consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	report, err := buildStatus(root, resolved)
	if err != nil {
		return stop(stderr, err.Error())
	}
	if *asJSON {
		data, err := json.MarshalIndent(report, "", "  ")
		if err != nil {
			return stop(stderr, err.Error())
		}
		fmt.Fprintf(stdout, "%s\n", data)
		return exitOK
	}
	printStatus(stdout, report)
	return exitOK
}

func runPlan(args []string, cwd string, stdout, stderr io.Writer) int {
	flags := flag.NewFlagSet("plan", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	consumer := consumerFlag(flags, cwd)
	asJSON := flags.Bool("json", false, "machine answer")
	if err := flags.Parse(args); err != nil {
		return stop(stderr, fmt.Sprintf("plan: %v; %s", err, usage))
	}
	if flags.NArg() != 0 {
		return stop(stderr, fmt.Sprintf("plan: unexpected argument %q", flags.Arg(0)))
	}
	root, err := findProducerRoot(cwd)
	if err != nil {
		return stop(stderr, err.Error())
	}
	resolved, err := absConsumer(*consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	ledger, err := ReadLedger(root)
	if err != nil {
		return stop(stderr, err.Error())
	}
	if problems := ValidateLedger(ledger, root); len(problems) > 0 {
		return stop(stderr, "реестр версий невалиден: "+summaryLine(problems))
	}
	report, err := buildPlan(root, resolved, ledger)
	if err != nil {
		return stop(stderr, err.Error())
	}
	if *asJSON {
		data, err := json.MarshalIndent(report, "", "  ")
		if err != nil {
			return stop(stderr, err.Error())
		}
		fmt.Fprintf(stdout, "%s\n", data)
		return exitOK
	}
	printPlan(stdout, report)
	return exitOK
}

func runApplyCommand(args []string, cwd string, stdout, stderr io.Writer) int {
	flags := flag.NewFlagSet("apply", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	consumer := consumerFlag(flags, cwd)
	opts := applyOptions{}
	flags.BoolVar(&opts.dryRun, "dry-run", false, "name the steps without executing")
	flags.BoolVar(&opts.resume, "resume", false, "continue an unfinished run")
	flags.BoolVar(&opts.abort, "abort", false, "return the consumer to BASE0")
	flags.StringVar(&opts.answer, "answer", "", "answer to the pending ask")
	flags.StringVar(&opts.profile, "profile", "", "active profile from roles_check for the act")
	flags.StringVar(&opts.rolesCheck, "roles-check", "", "roles_check result for the act")
	flags.BoolVar(&opts.json, "json", false, "machine answer")
	if err := flags.Parse(args); err != nil {
		return stop(stderr, fmt.Sprintf("apply: %v; %s", err, usage))
	}
	if flags.NArg() != 0 {
		return stop(stderr, fmt.Sprintf("apply: unexpected argument %q", flags.Arg(0)))
	}
	if opts.abort && (opts.resume || opts.dryRun) {
		return stop(stderr, "apply: --abort несовместим с --resume и --dry-run")
	}
	root, err := findProducerRoot(cwd)
	if err != nil {
		return stop(stderr, err.Error())
	}
	resolved, err := absConsumer(*consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	return applyRun(root, resolved, opts, stdout, stderr)
}

func runVerify(args []string, cwd string, stdout, stderr io.Writer) int {
	flags := flag.NewFlagSet("verify", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	consumer := consumerFlag(flags, cwd)
	opts := verifyOptions{}
	flags.StringVar(&opts.packageID, "package", "", "package id")
	flags.BoolVar(&opts.release, "release", false, "release gate")
	flags.BoolVar(&opts.json, "json", false, "machine answer")
	if err := flags.Parse(args); err != nil {
		return stop(stderr, fmt.Sprintf("verify: %v; %s", err, usage))
	}
	if flags.NArg() != 0 {
		return stop(stderr, fmt.Sprintf("verify: unexpected argument %q", flags.Arg(0)))
	}
	if opts.packageID != "" && opts.release {
		return stop(stderr, "verify: --package и --release несовместимы")
	}
	root, err := findProducerRoot(cwd)
	if err != nil {
		return stop(stderr, err.Error())
	}
	resolved, err := absConsumer(*consumer)
	if err != nil {
		return stop(stderr, err.Error())
	}
	return verifyRun(root, resolved, opts, stdout, stderr)
}
