package main

import (
	"fmt"
	"os"
)

func main() {
	cwd, err := os.Getwd()
	if err != nil {
		fmt.Fprintf(os.Stderr, "upgrade: %v\n", err)
		os.Exit(exitStop)
	}
	os.Exit(run(os.Args[1:], cwd, os.Stdout, os.Stderr))
}
