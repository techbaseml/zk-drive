//go:build windows

package main

import (
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"syscall"
	"unsafe"

	"github.com/wailsapp/go-webview2/pkg/edge"
	"github.com/wailsapp/go-webview2/webviewloader"
	"golang.org/x/sys/windows"
)

const (
	appTitle     = "ZK DRIVE | Meridian Life"
	wmSize       = 0x0005
	wmMove       = 0x0003
	wmClose      = 0x0010
	wmDestroy    = 0x0002
	wmTimer      = 0x0113
	startupTimer = 1
)

type point struct{ X, Y int32 }
type message struct {
	Hwnd           uintptr
	Message        uint32
	WParam, LParam uintptr
	Time           uint32
	Point          point
	Private        uint32
}
type windowClass struct {
	Size, Style                        uint32
	Procedure                          uintptr
	ClassExtra, WindowExtra            int32
	Instance, Icon, Cursor, Background uintptr
	MenuName, ClassName                *uint16
	SmallIcon                          uintptr
}

var user32 = windows.NewLazySystemDLL("user32.dll")
var kernel32 = windows.NewLazySystemDLL("kernel32.dll")
var ole32 = windows.NewLazySystemDLL("ole32.dll")
var procMessageBox = user32.NewProc("MessageBoxW")
var procDefWindow = user32.NewProc("DefWindowProcW")
var procDestroyWindow = user32.NewProc("DestroyWindow")
var procPostQuit = user32.NewProc("PostQuitMessage")
var procKillTimer = user32.NewProc("KillTimer")
var view *edge.Chromium
var embedded bool

func cstring(s string) *uint16 { return windows.StringToUTF16Ptr(s) }

func inform(s string) {
	procMessageBox.Call(0, uintptr(unsafe.Pointer(cstring(s))), uintptr(unsafe.Pointer(cstring(appTitle))), 0x00000030)
}

func startupFailure(err error) {
	inform(fmt.Sprintf("ZK DRIVE could not start. Windows 10/11 and Microsoft Edge WebView2 Runtime are required.\n\nOpen the included Readme for the official Microsoft download.\n\n%v", err))
	os.Exit(1)
}

func wndproc(hwnd uintptr, msg uint32, wParam, lParam uintptr) uintptr {
	switch msg {
	case wmSize:
		if embedded && view != nil && wParam != 1 {
			view.Resize()
		}
	case wmMove:
		if embedded && view != nil {
			_ = view.NotifyParentWindowPositionChanged()
		}
	case wmTimer:
		if wParam == startupTimer && !embedded {
			procKillTimer.Call(hwnd, startupTimer)
			startupFailure(fmt.Errorf("WebView2 startup took too long"))
		}
	case wmClose:
		if view != nil {
			view.ShuttingDown()
		}
		procDestroyWindow.Call(hwnd)
		return 0
	case wmDestroy:
		procPostQuit.Call(0)
		return 0
	}
	r, _, _ := procDefWindow.Call(hwnd, uintptr(msg), wParam, lParam)
	return r
}

func run() error {
	hr, _, _ := ole32.NewProc("OleInitialize").Call(0)
	if int32(hr) < 0 {
		return fmt.Errorf("unable to initialize Windows COM (0x%x)", uint32(hr))
	}
	defer ole32.NewProc("OleUninitialize").Call()

	version, err := webviewloader.GetAvailableCoreWebView2BrowserVersionString("")
	if err != nil {
		return fmt.Errorf("cannot find Microsoft Edge WebView2 Runtime: %w", err)
	}
	if version == "" {
		return fmt.Errorf("cannot find Microsoft Edge WebView2 Runtime")
	}

	local, err := os.UserCacheDir()
	if err != nil {
		return err
	}
	profile := filepath.Join(local, "ZK DRIVE", "WebView2")
	if err = os.MkdirAll(profile, 0700); err != nil {
		return err
	}

	instance, _, _ := kernel32.NewProc("GetModuleHandleW").Call(0)
	arrow, _, _ := user32.NewProc("LoadCursorW").Call(0, 32512)
	icon, _, _ := user32.NewProc("LoadIconW").Call(0, 32512)
	name := cstring("ZKDriveDesktopWindow")
	class := windowClass{
		Size: uint32(unsafe.Sizeof(windowClass{})), Style: 0x0003,
		Procedure: syscall.NewCallback(wndproc), Instance: instance,
		Icon: icon, SmallIcon: icon, Cursor: arrow, Background: 6, ClassName: name,
	}
	atom, _, regErr := user32.NewProc("RegisterClassExW").Call(uintptr(unsafe.Pointer(&class)))
	if atom == 0 {
		return fmt.Errorf("cannot register a desktop window: %w", regErr)
	}
	const useDefault = uintptr(0x80000000)
	hwnd, _, createErr := user32.NewProc("CreateWindowExW").Call(0, uintptr(unsafe.Pointer(name)),
		uintptr(unsafe.Pointer(cstring(appTitle))), 0x00CF0000, useDefault, useDefault, 1120, 680, 0, 0, instance, 0)
	if hwnd == 0 {
		return fmt.Errorf("cannot open desktop window: %w", createErr)
	}
	defer procDestroyWindow.Call(hwnd)
	timer, _, _ := user32.NewProc("SetTimer").Call(hwnd, startupTimer, 20000, 0)
	if timer == 0 {
		return fmt.Errorf("cannot start desktop initialization timer")
	}
	view = edge.NewChromium()
	view.DataPath = profile
	view.SetErrorCallback(startupFailure)
	if !view.Embed(hwnd) {
		return fmt.Errorf("cannot embed WebView2")
	}
	embedded = true
	procKillTimer.Call(hwnd, startupTimer)
	settings, err := view.GetSettings()
	if err != nil {
		return err
	}
	defer settings.Release()
	// The website needs scripts/WebGL but no access to a native host object or bridge.
	if err = settings.PutAreHostObjectsAllowed(false); err != nil {
		return err
	}
	if err = settings.PutIsWebMessageEnabled(false); err != nil {
		return err
	}
	if err = settings.PutIsStatusBarEnabled(false); err != nil {
		return err
	}
	if err = restrictNavigation(view); err != nil {
		return err
	}

	// Keep the standard caption and window controls; start maximized for keyboard play.
	user32.NewProc("ShowWindow").Call(hwnd, 3)
	view.Resize()
	view.Navigate(gameURL)
	if err = view.Show(); err != nil {
		return err
	}
	view.Focus()

	var event message
	for {
		result, _, err := user32.NewProc("GetMessageW").Call(uintptr(unsafe.Pointer(&event)), 0, 0, 0)
		if int32(result) < 0 {
			return fmt.Errorf("desktop message loop: %w", err)
		}
		if result == 0 {
			break
		}
		user32.NewProc("TranslateMessage").Call(uintptr(unsafe.Pointer(&event)))
		user32.NewProc("DispatchMessageW").Call(uintptr(unsafe.Pointer(&event)))
	}
	return nil
}

func main() {
	runtime.LockOSThread()
	if err := run(); err != nil {
		startupFailure(err)
	}
}
