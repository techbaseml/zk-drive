package main

import "testing"

func TestTrustedGamePage(t *testing.T) {
	for _, s := range []string{gameURL, "https://" + gameOrigin + "/game.html", "https://" + gameOrigin + ":443/"} {
		if !trustedGamePage(s) {
			t.Errorf("trusted URL rejected: %s", s)
		}
	}
	for _, s := range []string{"http://" + gameOrigin + "/game", "https://" + gameOrigin + ".example/game", "https://" + gameOrigin + "@example.net/", "https://abc@" + gameOrigin + "/", "https://" + gameOrigin + ":444/", "file:///game", "javascript:alert(1)", "not a URL"} {
		if trustedGamePage(s) {
			t.Errorf("untrusted URL allowed: %s", s)
		}
	}
}
