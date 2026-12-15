package main

import (
	"regexp"
	"strings"
)

// A consumer stamp carries a released tag (vMAJOR.MINOR.PATCH), a dev
// description of an untagged checkout (vMAJOR.MINOR.PATCH-N-gsha), a bare sha
// (a checkout without tags) or the word unknown (a checkout without git).
var (
	devRe = regexp.MustCompile(`^v(\d+)\.(\d+)\.(\d+)-(\d+)-g([0-9a-f]{7,40})$`)
	shaRe = regexp.MustCompile(`^[0-9a-f]{7,40}$`)
)

// stampVersion is a parsed consumer version. comparable is false for a bare
// sha: the ledger cannot say whether such a tree is below or above the base.
type stampVersion struct {
	semver     [3]int
	dev        bool
	comparable bool
	known      bool
}

// parseStampVersion parses a consumer version: a release tag, a dev
// description, a bare sha or unknown.
func parseStampVersion(value string) stampVersion {
	value = strings.TrimSpace(value)
	if _, ok := parseSemver(value); ok {
		parsed, _ := parseSemver(value)
		return stampVersion{semver: parsed, comparable: true, known: true}
	}
	if match := devRe.FindStringSubmatch(value); match != nil {
		parsed, _ := parseSemver("v" + match[1] + "." + match[2] + "." + match[3])
		return stampVersion{semver: parsed, dev: true, comparable: true, known: true}
	}
	if shaRe.MatchString(value) {
		return stampVersion{known: true}
	}
	return stampVersion{}
}

// describesDev reports an untagged checkout: its version is «старше базы» by
// decision 9, not a stop.
func describesDev(value string) bool {
	return parseStampVersion(value).dev
}
