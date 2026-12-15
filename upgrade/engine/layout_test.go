package main

import (
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"testing"

	"gopkg.in/yaml.v3"
)

// layoutsFile is the typed view of a layouts document: only the fields the
// roles-layout package has to keep or change are read.
type layoutsFile struct {
	PeakWindows []struct {
		Name string `yaml:"name"`
	} `yaml:"peak_windows"`
	Routes []struct {
		Name    string   `yaml:"name"`
		Family  string   `yaml:"family"`
		Peak    string   `yaml:"peak"`
		Target  string   `yaml:"peak_target"`
		Windows []string `yaml:"peak_windows"`
	} `yaml:"routes"`
	Layouts []struct {
		Name    string            `yaml:"name"`
		Active  bool              `yaml:"active"`
		Pool    []string          `yaml:"pool"`
		Roles   map[string]string `yaml:"roles"`
		Purpose string            `yaml:"purpose"`
	} `yaml:"layouts"`
}

// layoutsProducer builds a probe producer carrying the roles-layout package,
// the real matrix of the target version and the machine source of the core
// roles the package checks against.
func layoutsProducer(t *testing.T, packages ...string) string {
	t.Helper()
	producer := probeProducer(t, packages...)
	roles, err := os.ReadFile(filepath.Join(repoRoot(t), "skills", "init", "roles.py"))
	if err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(producer, "skills", "init", "roles.py")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, roles, 0o644); err != nil {
		t.Fatal(err)
	}
	matrix, err := os.ReadFile(filepath.Join(repoRoot(t),
		"plugins", "dsh-ontoship", "layouts.example.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	matrixPath := filepath.Join(producer, "plugins", "dsh-ontoship", "layouts.example.yaml")
	if err := os.WriteFile(matrixPath, matrix, 0o644); err != nil {
		t.Fatal(err)
	}
	return producer
}

// seedHostLayout puts the snapshot of the old live layout into an isolated DSH
// home, the way a consumer's machine holds it: outside the project, outside git.
func seedHostLayout(t *testing.T, dshHome string) string {
	t.Helper()
	body, err := os.ReadFile(filepath.Join(repoRoot(t),
		"upgrade", "probe", "layouts.old.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(dshHome, "ontoship", "layouts.yaml")
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, body, 0o644); err != nil {
		t.Fatal(err)
	}
	return path
}

// readLayouts parses a layouts document; a file the schema would refuse is a
// test failure, not a silent pass.
func readLayouts(t *testing.T, path string) layoutsFile {
	t.Helper()
	body, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	var document layoutsFile
	if err := yaml.Unmarshal(body, &document); err != nil {
		t.Fatalf("%s: %v", path, err)
	}
	return document
}

// layoutByName returns one layout of a document.
func layoutByName(t *testing.T, document layoutsFile, name string) (int, map[string]string) {
	t.Helper()
	for index, layout := range document.Layouts {
		if layout.Name == name {
			return index, layout.Roles
		}
	}
	t.Fatalf("раскладки %s нет в документе", name)
	return 0, nil
}

// roleNames lists a role set in a stable order.
func roleNames(roles map[string]string) []string {
	names := make([]string, 0, len(roles))
	for role := range roles {
		names = append(names, role)
	}
	sort.Strings(names)
	return names
}

// coreRoles reads the core roles from the machine source of the role registry:
// the test must not keep its own copy of the list.
func coreRoles(t *testing.T) []string {
	t.Helper()
	body, err := os.ReadFile(filepath.Join(repoRoot(t), "skills", "init", "roles.py"))
	if err != nil {
		t.Fatal(err)
	}
	block := string(body)
	start := strings.Index(block, "CORE_ROLES = (")
	if start < 0 {
		t.Fatal("roles.py: CORE_ROLES не найден")
	}
	block = block[start:]
	end := strings.Index(block, ")")
	if end < 0 {
		t.Fatal("roles.py: CORE_ROLES без закрывающей скобки")
	}
	var roles []string
	for _, match := range regexp.MustCompile(`"([a-z0-9][a-z0-9-]*)"`).FindAllStringSubmatch(block[:end], -1) {
		roles = append(roles, match[1])
	}
	return roles
}

// journalArtifacts lists the artifacts the run recorded, by package.
func journalArtifacts(journal *Journal, packageID string) []string {
	var paths []string
	for _, step := range journal.Steps {
		if step.Package == packageID {
			paths = append(paths, step.Artifacts...)
		}
	}
	return paths
}

// spec: docs/plans/upgrade-engine.md#Г7 — пакет roles-layout на снимке с
// реестром ролей: раскладка приведена к матрице целевой версии, реестр снят,
// повтор — skip, имена копий в журнале.
// Решения 11 и 18 разносят то же поведение: копии файлов вне git — предел
// отката, всё, что матрица несёт к выпуску, входит в пакет. Роли паков и
// active/purpose живого файла — одобренное отличие оператора, правило — в
// «Разборе расхождений» тикета 07.
func TestRolesLayoutSeedsTheMatrixOnTheProbe(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	matrix := readLayouts(t, filepath.Join(repoRoot(t),
		"plugins", "dsh-ontoship", "layouts.example.yaml"))

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s, stdout = %s", code, stderr, stdout)
	}

	produced := readLayouts(t, hostLayout)

	// Матрица целевой версии: две раскладки, crisis-dry снята.
	var names []string
	for _, layout := range produced.Layouts {
		names = append(names, layout.Name)
	}
	if strings.Join(names, ",") != "fresh,crisis" {
		t.Fatalf("раскладки = %v, want fresh и crisis без crisis-dry", names)
	}
	if len(produced.PeakWindows) != len(matrix.PeakWindows) {
		t.Fatalf("окна пика = %d, want %d из матрицы",
			len(produced.PeakWindows), len(matrix.PeakWindows))
	}
	if len(produced.Routes) != len(matrix.Routes) {
		t.Fatalf("маршруты = %d, want %d из матрицы", len(produced.Routes), len(matrix.Routes))
	}
	var peakKept bool
	for _, route := range produced.Routes {
		if route.Name == "cash-latest" {
			peakKept = route.Peak == "route" && route.Target == "cash-plan" &&
				len(route.Windows) == 2 && route.Family == "deepseek-flash"
		}
	}
	if !peakKept {
		t.Fatalf("маршруты потеряли пик и семейство: %#v", produced.Routes)
	}

	// Одинаковый набор ролей во всех раскладках: роли матрицы плюс роль пака.
	freshIndex, fresh := layoutByName(t, produced, "fresh")
	_, crisis := layoutByName(t, produced, "crisis")
	matrixFreshIndex, matrixFresh := layoutByName(t, matrix, "fresh")
	want := roleNames(matrixFresh)
	want = append(want, "reviewer-kontur-audit")
	sort.Strings(want)
	if got := roleNames(fresh); strings.Join(got, ",") != strings.Join(want, ",") {
		t.Fatalf("роли fresh = %v, want %v", got, want)
	}
	if got := roleNames(crisis); strings.Join(got, ",") != strings.Join(want, ",") {
		t.Fatalf("роли crisis = %v, want %v", got, want)
	}
	// Роль пака ведёт своим маршрутом в каждой раскладке, роли матрицы — из
	// матрицы: crisis в матрице сидит на прямом DeepSeek.
	if fresh["reviewer-kontur-audit"] != "q38" || crisis["reviewer-kontur-audit"] != "cash-pro" {
		t.Fatalf("роль пака потеряла маршрут: fresh=%q crisis=%q",
			fresh["reviewer-kontur-audit"], crisis["reviewer-kontur-audit"])
	}
	for role, route := range matrix.Layouts[matrixFreshIndex].Roles {
		if fresh[role] != route {
			t.Fatalf("роль %s = %q, want %q из матрицы", role, fresh[role], route)
		}
	}
	// Роли ядра — из машинного источника, а не из списка в тесте: покрытие
	// проверяется тем же файлом, что читает пакет.
	core := coreRoles(t)
	if len(core) == 0 {
		t.Fatal("роли ядра не прочитаны из skills/init/roles.py")
	}
	for _, role := range core {
		if fresh[role] == "" || crisis[role] == "" {
			t.Fatalf("роль ядра %s не покрыта: fresh=%q crisis=%q", role, fresh[role], crisis[role])
		}
	}
	// active и purpose — данные оператора: раскладка не переключается молча.
	// Снимок держит активной crisis, матрица — fresh: перенос виден по тому,
	// что активной осталась crisis.
	if produced.Layouts[freshIndex].Active || !produced.Layouts[freshIndex+1].Active {
		t.Fatalf("active не перенесён: %#v", produced.Layouts)
	}
	// purpose — свободный текст: двоеточие в нём не должно ломать YAML хоста.
	const crisisPurpose = "подписка заканчивается: прямой DeepSeek уже off-peak"
	if produced.Layouts[freshIndex+1].Purpose != crisisPurpose {
		t.Fatalf("purpose раскладки crisis потерян: %q", produced.Layouts[freshIndex+1].Purpose)
	}

	// Реестр ролей снят, дерево чисто: движок закоммитил свои пути.
	if _, ok := readFile(t, consumer, ".agents/config.toml"); ok {
		t.Fatal("реестр ролей остался в проекте")
	}
	if dirty := rawDirty(t, consumer); len(dirty) != 1 || dirty[0] != ".agents/upgrade/lock" {
		t.Fatalf("незакоммиченные пути после прогона: %#v", dirty)
	}

	// Журнал: пакет применён, имена копий лежат в журнале прогона.
	journal, err := readJournal(consumer)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	var verdict string
	for _, pkg := range journal.Packages {
		if pkg.ID == "roles-layout" {
			verdict = pkg.Verdict
		}
	}
	if verdict != "applicable" {
		t.Fatalf("verdict = %q, want applicable", verdict)
	}
	artifacts := journalArtifacts(journal, "roles-layout")
	if len(artifacts) != 2 {
		t.Fatalf("артефактов копий = %d (%v), want раскладка и реестр", len(artifacts), artifacts)
	}
	old, err := os.ReadFile(filepath.Join(repoRoot(t),
		"upgrade", "probe", "layouts.old.yaml"))
	if err != nil {
		t.Fatal(err)
	}
	var layoutCopy, registryCopy string
	for _, path := range artifacts {
		if !strings.HasPrefix(path, filepath.Join(dshHome, "state", "ontoship")) {
			t.Fatalf("копия вне DSH_HOME/state/ontoship: %s", path)
		}
		if strings.Contains(filepath.Base(path), "layouts.") {
			layoutCopy = path
		}
		if strings.Contains(filepath.Base(path), ".config.toml.") {
			registryCopy = path
		}
	}
	if layoutCopy == "" || registryCopy == "" {
		t.Fatalf("копии раскладки или реестра нет в журнале: %v", artifacts)
	}
	copied, err := os.ReadFile(layoutCopy)
	if err != nil || string(copied) != string(old) {
		t.Fatalf("копия раскладки не равна снимку до правки: %v", err)
	}
	registry, err := os.ReadFile(filepath.Join(repoRoot(t), "upgrade", "probe", "tree",
		".agents", "config.toml"))
	if err != nil {
		t.Fatal(err)
	}
	copiedRegistry, err := os.ReadFile(registryCopy)
	if err != nil || string(copiedRegistry) != string(registry) {
		t.Fatalf("копия реестра не равна реестру до правки: %v", err)
	}

	// Повтор на целевом состоянии — no-op, пакет виден как skip в плане.
	headBefore, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	code, stdout, stderr = applyConsumer(t, producer, consumer)
	if code != exitOK || !strings.Contains(stdout, "no-op") {
		t.Fatalf("повтор = %d, %q, stderr = %q", code, stdout, stderr)
	}
	headAfter, err := head(consumer)
	if err != nil {
		t.Fatal(err)
	}
	if headBefore != headAfter {
		t.Fatalf("no-op закоммитил изменение: %s -> %s", headBefore, headAfter)
	}
	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(planOut, "skip: roles-layout") {
		t.Fatalf("plan = %q, want skip: roles-layout", planOut)
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — без реестра ролей и при раскладке,
// равной матрице, пакет виден как skip в плане и журнале.
func TestRolesLayoutSkipsWithoutRegistryAndEqualMatrix(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)

	first := buildProbe(t)
	seedHostLayout(t, dshHome)
	if code, _, stderr := applyWithBriefs(t, producer, first); code != exitOK {
		t.Fatalf("первый прогон: exit = %d, stderr = %s", code, stderr)
	}
	seeded, err := os.ReadFile(filepath.Join(dshHome, "ontoship", "layouts.yaml"))
	if err != nil {
		t.Fatal(err)
	}

	second := buildProbe(t)
	path := filepath.Join(second, ".agents", "config.toml")
	if err := os.Remove(path); err != nil {
		t.Fatal(err)
	}
	for _, args := range [][]string{{"add", "-A"}, {"commit", "-m", "без реестра ролей"}} {
		if _, err := git(second, args...); err != nil {
			t.Fatal(err)
		}
	}

	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", second)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(planOut, "skip: roles-layout") {
		t.Fatalf("plan = %q, want skip: roles-layout", planOut)
	}

	code, stdout, stderr := applyWithBriefs(t, producer, second)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s, stdout = %s", code, stderr, stdout)
	}
	journal, err := readJournal(second)
	if err != nil || journal == nil {
		t.Fatalf("journal = %#v, err = %v", journal, err)
	}
	var verdict string
	for _, pkg := range journal.Packages {
		if pkg.ID == "roles-layout" {
			verdict = pkg.Verdict
		}
	}
	if verdict != "skip" {
		t.Fatalf("verdict = %q, want skip в журнале", verdict)
	}
	// Пакет не тронул раскладку: skip не переписывает равный файл.
	after, err := os.ReadFile(filepath.Join(dshHome, "ontoship", "layouts.yaml"))
	if err != nil || string(after) != string(seeded) {
		t.Fatalf("файл раскладки изменился на skip: %v", err)
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — набор ролей живой раскладки
// сверяется в обе стороны: роль, которую несёт не каждая раскладка, —
// стоп с названной причиной, а не потеря строки.
func TestRolesLayoutStopsOnMixedRoleSet(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	body, err := os.ReadFile(hostLayout)
	if err != nil {
		t.Fatal(err)
	}
	const marker = "      reviewer-kontur-audit: cash-pro\n    purpose:"
	if !strings.Contains(string(body), marker) {
		t.Fatal("снимок не несёт роли пака в crisis")
	}
	mixed := strings.Replace(string(body), marker,
		"      reviewer-kontur-audit: cash-pro\n      reviewer-kontur-extra: cash\n    purpose:", 1)
	if err := os.WriteFile(hostLayout, []byte(mixed), 0o644); err != nil {
		t.Fatal(err)
	}

	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "набор ролей раскладок разный") {
		t.Fatalf("stderr = %q, want the named role-set refusal", stderr)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); !ok {
		t.Fatal("реестр снят, хотя переход остановлен")
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — роль вне матрицы с маршрутом вне
// матрицы — стоп с названной причиной, а не догадка о маршруте.
func TestRolesLayoutStopsOnRoleWithForeignRoute(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	body, err := os.ReadFile(hostLayout)
	if err != nil {
		t.Fatal(err)
	}
	// cash-enterprise в матрицу не входит: маршрут роли пака
	// пришлось бы угадывать.
	broken := strings.ReplaceAll(string(body),
		"reviewer-kontur-audit: q38", "reviewer-kontur-audit: cash-enterprise")
	if broken == string(body) {
		t.Fatal("снимок не содержит роль пака на маршруте q38")
	}
	if err := os.WriteFile(hostLayout, []byte(broken), 0o644); err != nil {
		t.Fatal(err)
	}

	code, _, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitStop {
		t.Fatalf("exit = %d, want %d", code, exitStop)
	}
	if !strings.Contains(stderr, "вне матрицы") {
		t.Fatalf("stderr = %q, want the named route refusal", stderr)
	}
	if _, ok := readFile(t, consumer, ".agents/config.toml"); !ok {
		t.Fatal("реестр снят, хотя переход остановлен")
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — манифест объявляет применимость
// «реестр есть или раскладка расходится с матрицей», skip и шаги с
// ожиданиями и evidence; verify --package зелёный.
func TestRolesLayoutPackageVerifies(t *testing.T) {
	code, stdout, stderr := runEngine(t, repoRoot(t), "verify", "--package", "roles-layout")
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(stdout, "verify: ok") {
		t.Fatalf("stdout = %q", stdout)
	}
	manifest, err := ValidatePackage(repoRoot(t), "roles-layout")
	if err != nil {
		t.Fatal(err)
	}
	if manifest.OnInapplicable != "skip" || len(manifest.AppliesWhen) != 1 {
		t.Fatalf("manifest = %#v, want the skip policy and one predicate", manifest)
	}
	predicate := manifest.AppliesWhen[0]
	for _, want := range []string{"test -f .agents/config.toml", " equal ", "roles-layout"} {
		if !strings.Contains(predicate, want) {
			t.Fatalf("предикат = %q, want %q", predicate, want)
		}
	}
	var actions []string
	for index, step := range manifest.Steps {
		if step.Type != "run" || step.Expect == "" || step.Evidence == "" {
			t.Fatalf("step %d = %#v, want run с ожиданием и evidence", index+1, step)
		}
		actions = append(actions, step.Payload)
	}
	for _, want := range []string{" check ", " copy ", " seed "} {
		if !strings.Contains(strings.Join(actions, "\n"), want) {
			t.Fatalf("шаги = %#v, want %q", actions, want)
		}
	}
}

// spec: docs/plans/upgrade-engine.md#Г7 — предикат применимости: реестра нет,
// но раскладка расходится с матрицей — пакет применяется и приводит её.
func TestRolesLayoutAppliesWithoutRegistryWhenTheLayoutDiffers(t *testing.T) {
	producer := layoutsProducer(t, "roles-layout")
	consumer := buildProbe(t)
	dshHome := t.TempDir()
	t.Setenv("DSH_HOME", dshHome)
	hostLayout := seedHostLayout(t, dshHome)
	path := filepath.Join(consumer, ".agents", "config.toml")
	if err := os.Remove(path); err != nil {
		t.Fatal(err)
	}
	for _, args := range [][]string{{"add", "-A"}, {"commit", "-m", "без реестра ролей"}} {
		if _, err := git(consumer, args...); err != nil {
			t.Fatal(err)
		}
	}

	code, planOut, stderr := runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if strings.Contains(planOut, "skip: roles-layout") {
		t.Fatalf("plan = %q, want применимый пакет без реестра", planOut)
	}
	if !strings.Contains(planOut, "roles-layout: run ") {
		t.Fatalf("plan = %q, want шаг пакета roles-layout", planOut)
	}

	code, stdout, stderr := applyWithBriefs(t, producer, consumer)
	if code != exitOK {
		t.Fatalf("exit = %d, stderr = %s, stdout = %s", code, stderr, stdout)
	}
	produced := readLayouts(t, hostLayout)
	var names []string
	for _, layout := range produced.Layouts {
		names = append(names, layout.Name)
	}
	if strings.Join(names, ",") != "fresh,crisis" {
		t.Fatalf("раскладки = %v, want fresh и crisis", names)
	}
	code, planOut, stderr = runEngine(t, producer, "plan", "--consumer", consumer)
	if code != exitOK {
		t.Fatalf("plan exit = %d, stderr = %s", code, stderr)
	}
	if !strings.Contains(planOut, "skip: roles-layout") {
		t.Fatalf("plan после прогона = %q, want skip", planOut)
	}
}
