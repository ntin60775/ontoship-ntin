package main

import (
	"encoding/json"
	"os"
	"reflect"
	"sort"
	"testing"
)

// spec: docs/plans/upgrade-engine.md#Г4 — схема печати upgrade/stamp.schema.json
// создаётся здесь, status и verify читают печать по ней: одно поле — один
// носитель, форма схемы и формы структуры не расходятся.

type stampProperty struct {
	Const string   `json:"const"`
	Enum  []string `json:"enum"`
}

type schemaFile struct {
	Schema     string                   `json:"$schema"`
	ID         string                   `json:"$id"`
	Required   []string                 `json:"required"`
	Properties map[string]stampProperty `json:"properties"`
}

func TestStampSchemaMatchesStampStruct(t *testing.T) {
	data, err := os.ReadFile("../stamp.schema.json")
	if err != nil {
		t.Fatalf("stamp.schema.json: %v", err)
	}
	var schema schemaFile
	if err := json.Unmarshal(data, &schema); err != nil {
		t.Fatalf("stamp.schema.json: %v", err)
	}
	if schema.Schema == "" || schema.ID == "" {
		t.Fatal("the schema file carries no $schema or $id")
	}
	if got := schema.Properties["schema"].Const; got != stampSchema {
		t.Fatalf("schema const = %q, want %q", got, stampSchema)
	}
	var fields []string
	typ := reflect.TypeOf(Stamp{})
	for index := 0; index < typ.NumField(); index++ {
		fields = append(fields, typ.Field(index).Tag.Get("json"))
	}
	sort.Strings(fields)
	required := append([]string{}, schema.Required...)
	sort.Strings(required)
	if !reflect.DeepEqual(fields, required) {
		t.Fatalf("stamp fields %v do not match the schema required %v", fields, required)
	}
	for _, channel := range []string{"copy", "link", "unknown"} {
		found := false
		for _, value := range schema.Properties["channel"].Enum {
			if value == channel {
				found = true
			}
		}
		if !found {
			t.Fatalf("channel %q is missing from the schema enum", channel)
		}
	}
}
