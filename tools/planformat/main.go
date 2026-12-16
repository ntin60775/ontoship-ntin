// Command planformat validates and migrates the format of plan specs.
package main

import (
	"fmt"
	"io"
	"os"
)

const usage = `usage: planformat <check|migrate> <project>

  check    validate plan specs under docs/plans/
  migrate  rename Готово, move Решения to the end, add an empty Решения`

func main() {
	os.Exit(run(os.Args[1:], os.Stdout, os.Stderr))
}

func run(args []string, stdout, stderr io.Writer) int {
	if len(args) != 2 {
		return refuse(stderr, usage)
	}
	switch args[0] {
	case "check":
		return runCheck(args[1], stdout, stderr)
	case "migrate":
		return runMigrate(args[1], stdout, stderr)
	default:
		return refuse(stderr, fmt.Sprintf("неизвестная подкоманда %q; %s", args[0], usage))
	}
}
