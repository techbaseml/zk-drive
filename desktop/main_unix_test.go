//go:build linux || darwin

package main

import "testing"

func TestBrowserCommand(t *testing.T) {
  command, args := browserCommand()
  if command != "/usr/bin/open" && command != "xdg-open" { t.Fatal(command) }
  if len(args) != 1 || args[0] != gameURL { t.Fatal(args) }
}
