//go:build linux || darwin

package main

import (
  "fmt"
  "os"
  "os/exec"
  "runtime"
)

func browserCommand() (string, []string) {
  if runtime.GOOS == "darwin" { return "/usr/bin/open", []string{gameURL} }
  return "xdg-open", []string{gameURL}
}

func main() {
  if len(os.Args) == 2 && os.Args[1] == "--check" {
    fmt.Println(gameURL)
    return
  }
  if len(os.Args) != 1 {
    fmt.Fprintln(os.Stderr, "Usage: zk-drive [--check]")
    os.Exit(2)
  }
  command, args := browserCommand()
  cmd := exec.Command(command, args...)
  cmd.Stdout = os.Stdout
  cmd.Stderr = os.Stderr
  if err := cmd.Run(); err != nil {
    fmt.Fprintf(os.Stderr, "Could not open ZK DRIVE: %v. Open %s in a supported browser.\n", err, gameURL)
    os.Exit(1)
  }
}
