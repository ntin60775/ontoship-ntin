module ontoship/upgrade/engine

go 1.27.1

// Manifests are YAML and Go's standard library has no YAML parser.
// The project's stdlib-only rule covers the Python KB engine, not this Go CLI.
require gopkg.in/yaml.v3 v3.0.1
