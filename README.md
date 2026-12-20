<p align="center"><img src="art/icon.svg" width="104" alt="ZK DRIVE logo"></p>

# ZK DRIVE | Meridian Life
**Built by ZK LABS · TechBaseML**

An open-world driving and life simulation inspired by Kerala, India. Explore Meridian, drive, work, discover scenic roads, buy vehicles and build a life.

![Meridian coastal road — original title illustration, not gameplay footage](art/meridian-launch.svg)

**[Play in your browser](https://zkdrivegame.sanjaykrishnacvra.chatgpt.site/game)** · **[Desktop releases](https://github.com/techbaseml/zk-drive/releases)**

## Meridian Life v53
- Explore coastal highways, challenging off-road trails, forest viewpoints and ferry destinations.
- Drive detailed vehicles with cockpit cameras, day/night cycles, weather, fuel, damage and repair.
- Make a living with jobs, dealerships, services, property purchases and café visits.
- Create multiplayer rooms, meet friends and drive together. Voice is optional.
- Discover hidden challenges, collectible unlocks and date-based seasonal events.
- Save your game, record driving clips and download them.

## Downloads

Choose the asset for your operating system from **[Releases](https://github.com/techbaseml/zk-drive/releases)**.

| Platform | Package | Runtime |
|---|---|---|
| Windows 10 (64-bit) | Windows 10 x64 ZIP | Microsoft Edge WebView2 |
| Windows 11 (64-bit) | Windows 11 x64 ZIP | Microsoft Edge WebView2 |
| Ubuntu / Debian x64 or ARM64 | .deb | Current desktop browser + xdg-utils |
| Other Linux x64 or ARM64 | .tar.gz | Current desktop browser + xdg-open |
| macOS Intel | macOS x64 ZIP | macOS 13+ and current browser |
| macOS Apple silicon | macOS arm64 ZIP | macOS 13+ and current browser |

Windows 10 and 11 share the same WebView2 launcher, packaged separately for convenience. Linux and Mac launchers open the live site in your desktop browser. All packages require an internet connection and a WebGL-capable graphics setup; they are not offline game builds. Windows 7/8/8.1 and earlier are **not supported** by the current launcher/runtime. Android and iOS intentionally do not load the heavy game.

## Installation
- **Windows:** Extract the ZIP and open the EXE. Install [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) if missing.
- **Ubuntu:** Open the .deb with your package installer, or run `sudo apt install ./ZK-DRIVE-v53-Ubuntu-x64.deb` (use the correct filename for your CPU).
- **Linux:** Extract the archive, then run `./zk-drive`.
- **Mac:** Extract the ZIP and open ZK DRIVE.app. The app is not notarized.
- **Browser:** Use the Play link on a compatible desktop browser.

The launchers are not publicly signed/notarized. If your security software blocks them, use the browser version rather than disabling protection. The launcher source is provided in this repository; the live game is hosted separately.

### Verification
The web release passed 82 automated suites and a production build. Desktop builds verify package integrity and launcher behavior in CI; actual WebGL gameplay, FPS and audio on individual Windows, Linux and Mac hardware are not certified.

## Credits
ZK LABS | TechBaseML · Developer: Sanjay Krishna.
