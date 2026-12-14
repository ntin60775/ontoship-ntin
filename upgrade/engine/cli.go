package main

import (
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
	usage    = "usage: upgrade verify --package <id>"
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
				return "", fmt.Errorf("producer root check: %s is a directory", ledger)
			}
			return dir, nil
		}
		if !errors.Is(err, fs.ErrNotExist) {
			return "", err
		}
		parent := filepath.Dir(dir)
		if parent == dir {
			return "", fmt.Errorf(
				"not inside producer checkout: upgrade/ledger.yaml not found from %s", start)
		}
		dir = parent
	}
}

func stop(stderr io.Writer, message string) int {
	fmt.Fprintf(stderr, "upgrade: %s\n", message)
	return exitStop
}

// run executes one CLI invocation. cwd is the working directory of the
// invocation; root lookup starts there.
func run(args []string, cwd string, stdout, stderr io.Writer) int {
	if len(args) == 0 {
		return stop(stderr, usage)
	}
	switch args[0] {
	case "verify":
		return runVerify(args[1:], cwd, stdout, stderr)
	default:
		return stop(stderr, fmt.Sprintf("unknown command %q; %s", args[0], usage))
	}
}

func runVerify(args []string, cwd string, stdout, stderr io.Writer) int {
	flags := flag.NewFlagSet("verify", flag.ContinueOnError)
	flags.SetOutput(io.Discard)
	packageID := flags.String("package", "", "package id")
	if err := flags.Parse(args); err != nil {
		return stop(stderr, fmt.Sprintf("verify: %v; %s", err, usage))
	}
	if flags.NArg() != 0 {
		return stop(stderr, fmt.Sprintf("verify: unexpected argument %q", flags.Arg(0)))
	}
	if *packageID == "" {
		return stop(stderr, "verify: missing --package <id>")
	}
	root, err := findProducerRoot(cwd)
	if err != nil {
		return stop(stderr, err.Error())
	}
	manifest, err := ValidatePackage(root, *packageID)
	if err != nil {
		return stop(stderr, err.Error())
	}
	fmt.Fprintf(stdout, "package %s: ok (to %s, %d steps)\n",
		manifest.ID, manifest.To, len(manifest.Steps))
	return exitOK
}
