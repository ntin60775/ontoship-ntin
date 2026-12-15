package miniregex

import (
	"fmt"
	"strings"
	"testing"
	"time"
)

type hiddenValidCase struct {
	pattern string
	input   string
	want    bool
}

func TestHiddenValid(t *testing.T) {
	cases := []hiddenValidCase{
		{"", "", true},
		{"", "a", false},
		{"a", "a", true},
		{"a", "b", false},
		{"a", "aa", false},
		{"abc", "abc", true},
		{"abc", "ab", false},
		{".", "a", true},
		{".", "", false},
		{".", "ж", true},
		{"..", "ж", false},
		{"пр.f", "прxf", true},
		{"пр.f", "пржf", true},
		{"a.c", "abc", true},
		{"a.c", "ac", false},

		{"a*", "", true},
		{"a*", "aaa", true},
		{"a*", "b", false},
		{"a+", "a", true},
		{"a+", "aaa", true},
		{"a+", "", false},
		{"a?", "", true},
		{"a?", "a", true},
		{"a?", "aa", false},
		{"ab*c", "ac", true},
		{"ab*c", "abc", true},
		{"ab*c", "abbc", true},
		{"ab*c", "abx", false},
		{"a*b*", "", true},
		{"a*b*", "aaabbb", true},
		{"a*b*", "abab", false},
		{".+", "abc", true},
		{".+", "", false},
		{".*", "", true},
		{".*", "abc", true},
		{"a.*z", "abcz", true},
		{"a.*z", "az", true},
		{"a.*z", "ab", false},

		{"(ab)+", "abab", true},
		{"(ab)+", "ab", true},
		{"(ab)+", "aba", false},
		{"(ab)+", "", false},
		{"a|b", "a", true},
		{"a|b", "b", true},
		{"a|b", "ab", false},
		{"a|b", "", false},
		{"a|ab", "ab", true},
		{"(a|ab)c", "abc", true},
		{"(a|ab)c", "ac", true},
		{"(a|ab)c", "abcd", false},
		{"(a|b)*", "abba", true},
		{"(a|b)*", "", true},
		{"(a|b)*", "c", false},
		{"(a?)*", "", true},
		{"(a?)*", "aaa", true},
		{"(a?)*", "b", false},
		{"((a)*)*", "aa", true},
		{"((a)*)*", "", true},
		{"(a|b)*c", "ababc", true},
		{"(a|b)*c", "abab", false},
		{"a(a|b)*b", "ab", true},
		{"a(a|b)*b", "aab", true},
		{"a(a|b)*b", "abb", true},
		{"a(a|b)*b", "a", false},
		{"(ab|a)(bc|c)", "abc", true},
		{"(ab|a)(bc|c)", "ac", true},
		{"(ab|a)(bc|c)", "abbc", true},
		{"(ab|a)(bc|c)", "abcc", false},
		{"(a|b?)+c", "c", true},
		{"(a|b?)+c", "ac", true},
		{"(a|b?)+c", "bc", true},
		{"(a|b?)+c", "b", false},
		{"(a*)*b", "b", true},
		{"(a*)*b", "aaaab", true},
		{"(a*)*b", "aaa", false},
		{"(a+)+b", "b", false},
		{"(a+)+b", "aaab", true},
		{"(a+)+b", "aaa", false},
		{"(a|aa)+b", "aaab", true},
		{"(a|aa)+b", "aaa", false},
		{"(a|aa)+c", "aaac", true},
		{"(a|aa)+c", "aaaa", false},

		{"[abc]", "b", true},
		{"[abc]", "d", false},
		{"[abc]", "", false},
		{"[abc]", "bb", false},
		{"[a-c]+", "abcabc", true},
		{"[a-c]+", "abd", false},
		{"[^a-c]", "d", true},
		{"[^a-c]", "b", false},
		{"[^a-c]", "", false},
		{"[]a]", "]", true},
		{"[]a]", "a", true},
		{"[]a]", "b", false},
		{"[-a]", "-", true},
		{"[-a]", "a", true},
		{"[-a]", "b", false},
		{"[a-]", "-", true},
		{"[a-]", "a", true},
		{"[a\\-z]", "-", true},
		{"[a\\-z]", "b", false},
		{"[a\\-z]", "z", true},
		{"[]]", "]", true},
		{"[^]]", "a", true},
		{"[^]]", "]", false},
		{"[.]", ".", true},
		{"[.]", "a", false},
		{"[a^]", "^", true},
		{"[a^]", "a", true},

		{"a\\.b", "a.b", true},
		{"a\\.b", "axb", false},
		{"\\*", "*", true},
		{"\\+", "+", true},
		{"\\?", "?", true},
		{"\\\\", "\\", true},
		{"\\)", ")", true},
		{"\\(", "(", true},
		{"\\[", "[", true},
		{"\\^", "^", true},
		{"\\$", "$", true},
		{"a\\|b", "a|b", true},
		{"a\\|b", "ab", false},

		{"^abc$", "abc", true},
		{"^abc$", "xabc", false},
		{"^abc$", "abcx", false},
		{"^a", "a", true},
		{"^a", "ba", false},
		{"a$", "a", true},
		{"a$", "ab", false},
		{"^$", "", true},
		{"^$", "a", false},
		{"a^b", "a^b", false},
		{"a^b", "ab", false},
		{"a$b", "ab", false},

		{"ж*", "жжж", true},
		{"ж*", "", true},
		{"ж+", "жж", true},
		{"ж+", "жx", false},
		{"[а-я]+", "слово", true},
		{"[а-я]+", "слово1", false},
		{".", "😀", true},
		{"[^a]", "ж", true},
		{"[^a]", "a", false},

		{"a{2}", "a{2}", true},
		{"a{2}", "aa", false},
	}

	deep := strings.Repeat("(", 200) + "a" + strings.Repeat(")", 200)
	long := strings.Repeat("a", 10000)
	cases = append(cases,
		hiddenValidCase{deep, "a", true},
		hiddenValidCase{deep, "b", false},
		hiddenValidCase{long, long, true},
		hiddenValidCase{long, strings.Repeat("a", 9999), false},
	)

	for i, c := range cases {
		i, c := i, c
		t.Run(fmt.Sprintf("case_%03d", i), func(t *testing.T) {
			got, err := Match(c.pattern, c.input)
			if err != nil {
				t.Fatalf("Match(%q, %q) returned error: %v", c.pattern, c.input, err)
			}
			if got != c.want {
				t.Fatalf("Match(%q, %q) = %v, want %v", c.pattern, c.input, got, c.want)
			}
		})
	}
}

func TestHiddenInvalid(t *testing.T) {
	patterns := []string{
		"(", ")", "a)", "[abc", "[", "[]", "[^]", "[z-a]", "[a-", "\\",
		"*", "+", "?", "*a", "+a", "?a", "a**", "a+?", "a??", "a*?",
		"()", "(|)", "a|", "|a", "((a)", "(a))", "(a|)", "|", "(*a)", "a|*",
		"[^", "a\\", "a[b", "abc(",
	}
	for i, p := range patterns {
		i, p := i, p
		t.Run(fmt.Sprintf("case_%03d", i), func(t *testing.T) {
			_, err := Match(p, "a")
			if err == nil {
				t.Fatalf("Match(%q, %q) returned nil error, want error", p, "a")
			}
		})
	}
}

func hiddenStress(t *testing.T, pattern, input string, want bool) {
	t.Helper()
	start := time.Now()
	got, err := Match(pattern, input)
	elapsed := time.Since(start)
	if err != nil {
		t.Fatalf("Match(%q, len(input)=%d) returned error: %v", pattern, len(input), err)
	}
	if got != want {
		t.Fatalf("Match(%q, len(input)=%d) = %v, want %v", pattern, len(input), got, want)
	}
	if elapsed > 2*time.Second {
		t.Fatalf("Match(%q, len(input)=%d) too slow: %v", pattern, len(input), elapsed)
	}
}

func TestHiddenStressAb(t *testing.T) {
	hiddenStress(t, "(a+)+b", strings.Repeat("a", 5000), false)
}

func TestHiddenStressAbMatch(t *testing.T) {
	hiddenStress(t, "(a+)+b", strings.Repeat("a", 5000)+"b", true)
}

func TestHiddenStressAlt(t *testing.T) {
	hiddenStress(t, "(a|aa)+c", strings.Repeat("a", 5000), false)
}

func TestHiddenStressAltMatch(t *testing.T) {
	hiddenStress(t, "(a|aa)+c", strings.Repeat("a", 5000)+"c", true)
}

func TestHiddenStressNested(t *testing.T) {
	hiddenStress(t, "((a*)*)*b", strings.Repeat("a", 5000), false)
}

func TestHiddenStressNestedMatch(t *testing.T) {
	hiddenStress(t, "((a*)*)*b", strings.Repeat("a", 5000)+"b", true)
}

func TestHiddenStressEmptyLoop(t *testing.T) {
	hiddenStress(t, "(a?)*", strings.Repeat("a", 5000), true)
}
