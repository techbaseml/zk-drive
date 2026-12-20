//go:build windows

package main

import "github.com/wailsapp/go-webview2/pkg/edge"

func restrictNavigation(view *edge.Chromium) error {
	// Scope the filter to HTML documents. Requests for game JS, textures, audio,
	// cloud API and WebRTC still proceed normally within the runtime's sandbox.
	view.WebResourceRequestedCallback = func(request *edge.ICoreWebView2WebResourceRequest, args *edge.ICoreWebView2WebResourceRequestedEventArgs) {
		uri, err := request.GetUri()
		if err == nil && trustedGamePage(uri) {
			return
		}
		res, err := view.Environment().CreateWebResourceResponse(
			nil, 403,
			"Forbidden", "Content-Type: text/plain; charset=utf-8\r\nCache-Control: no-store\r\n")
		if err != nil {
			return
		}
		defer res.Release()
		_ = args.PutResponse(res)
	}
	view.AddWebResourceRequestedFilter("*", edge.COREWEBVIEW2_WEB_RESOURCE_CONTEXT_DOCUMENT)
	return nil
}
