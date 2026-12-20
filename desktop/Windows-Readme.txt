ZK DRIVE | Meridian Life
Windows desktop launcher (x64)
================================

1. Extract the ZIP to a folder of your choice.
2. On 64-bit Windows 10 or Windows 11, open ZK-DRIVE-Windows-x64.exe.
3. Log in to your existing ZK DRIVE account to open your cloud save.
   This is an online desktop window for the website, not an offline build.
   It runs the live website and receives updates when the site is updated.

Requirements:
 • Windows 10/11 x64, internet, and a WebGL-capable graphics driver.
 • Microsoft Edge WebView2 Evergreen Runtime. If the app says it is
   missing, download Evergreen Bootstrapper from Microsoft's official page:
   https://developer.microsoft.com/en-in/microsoft-edge/webview2/
   The launcher does not download or install it for you.

The app is unsigned. Windows SmartScreen can flag newly built unsigned apps.
Do not disable SmartScreen, Defender, or other protection for this app. If you
prefer not to run the executable, use the official website in your browser:
https://zkdrivegame.sanjaykrishnacvra.chatgpt.site/game

The launcher opens a dedicated local browser profile at
%LOCALAPPDATA%\ZK DRIVE\WebView2. You may need to log in even if you already
signed in in your usual browser. The website handles your cloud save, game
account and multiplayer. Microphone access, if requested by an in-game voice
feature, is controlled by the runtime's normal permission prompt; the wrapper
does not grant it. No native commands are callable from the webpage.

Testing: the app was cross-built on Linux and verified as a Windows x64
desktop executable. Windows startup, gameplay performance, and microphone
behavior still need testing on an actual Windows device. If WebGL is not
available on your device, the wrapper will not make it available.

Source files and third-party notices are included in this ZIP. This wrapper
does not copy or modify the game itself or make offline files available.

First playtest: open the game, log in, choose Low graphics, then press
Start Engine. Test steering, audio, exiting/re-entering the car, and leave
and reopen to confirm saves. Use a second device to verify multiplayer
and explicitly opt in before testing voice.
