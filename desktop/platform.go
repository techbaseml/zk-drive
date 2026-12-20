package main

import (
	"net/url"
	"strings"
)

const gameOrigin = "zkdrivegame.sanjaykrishnacvra.chatgpt.site"
const gameURL = "https://" + gameOrigin + "/game"

// This applies to top-level navigation only; resource handling belongs to the
// WebView2 browser, and is not intercepted by native app code.
func trustedGamePage(raw string) bool {
	u, err := url.Parse(raw)
	return err == nil && u.Scheme == "https" && u.User == nil && strings.EqualFold(u.Hostname(), gameOrigin) && (u.Port() == "" || u.Port() == "443")
}
