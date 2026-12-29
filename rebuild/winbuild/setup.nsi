Unicode true
RequestExecutionLevel user
!include "MUI2.nsh"
!include "nsDialogs.nsh"
SetCompressor zlib
Name "ZK DRIVE | Meridian Life v${VERSION}"
Caption "ZK DRIVE | Meridian Life Setup / Update"
OutFile "ZK-DRIVE-${VERSION}-win-x64-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\ZK DRIVE"
InstallDirRegKey HKCU "Software\ZK DRIVE" "InstallLocation"
ShowInstDetails show
ShowUninstDetails show
SetDatablockOptimize off
Var shortcutButton
Var addShortcut
Var updateInstall
!define MUI_ICON "payload/meridian.ico"
!define MUI_UNICON "payload/meridian.ico"
!define MUI_WELCOMEPAGE_TITLE "Install or update ZK DRIVE | Meridian Life"
!define MUI_WELCOMEPAGE_TEXT "This wizard installs or updates Meridian Life. Your saved cars, money, property and local account are kept. Close the game before continuing."
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
Page custom ShortcutPage ShortcutPageLeave
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\ZK DRIVE.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Launch ZK DRIVE Meridian Life"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
  SetShellVarContext current
  StrCpy $addShortcut ${BST_CHECKED}
  StrCpy $updateInstall 0
  IfFileExists "$INSTDIR\resources\app.asar" 0 +2
  StrCpy $updateInstall 1
FunctionEnd
Function ShortcutPage
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}
  ${NSD_CreateLabel} 0 0 100% 24u "Choose whether to add a desktop icon. Your saved cars, money and property are kept."
  Pop $0
  ${NSD_CreateCheckbox} 0 30u 100% 14u "Create ZK DRIVE desktop shortcut"
  Pop $shortcutButton
  ${NSD_SetState} $shortcutButton $addShortcut
  nsDialogs::Show
FunctionEnd
Function ShortcutPageLeave
  ${NSD_GetState} $shortcutButton $addShortcut
FunctionEnd

!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\ZK DRIVE"
!define LINK "ZK DRIVE Meridian Life.lnk"
Section
  SetShellVarContext current
  retry:
    IfFileExists "$INSTDIR\ZK DRIVE.exe" 0 install
    System::Call 'kernel32::CreateFileW(w "$INSTDIR\ZK DRIVE.exe", i 0x40000000, i 0, p 0, i 3, i 0x80, p 0) p.r0'
    StrCmp $0 -1 busy
    System::Call 'kernel32::CloseHandle(p r0)'
    Goto install
  busy:
    IfSilent failed
    MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "ZK DRIVE is still open or its files are locked. Save and close ZK DRIVE (including any background processes), then click Retry to continue. No game files have been replaced yet." IDRETRY retry IDCANCEL failed
  install:
    SetOutPath "$INSTDIR"
    SetOverwrite on
    ClearErrors
    File /r "payload/*"
    IfErrors failed
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    WriteRegStr HKCU "Software\ZK DRIVE" "InstallLocation" "$INSTDIR"
    WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayName" "ZK DRIVE | Meridian Life"
    WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayVersion" "${VERSION}"
    WriteRegStr HKCU "${UNINSTALL_KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
    WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayIcon" "$INSTDIR\meridian.ico"
    CreateShortcut "$SMPROGRAMS\${LINK}" "$INSTDIR\ZK DRIVE.exe" "" "$INSTDIR\meridian.ico"
    IfSilent done
    StrCmp $addShortcut ${BST_CHECKED} 0 +2
    CreateShortcut "$DESKTOP\${LINK}" "$INSTDIR\ZK DRIVE.exe" "" "$INSTDIR\meridian.ico"
    Goto done
  failed:
    SetErrorLevel 2
    Abort "The game files could not be replaced. Close all ZK DRIVE windows and run Setup again."
  done:
SectionEnd

Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\${LINK}"
  Delete "$DESKTOP\${LINK}"
  !include "uninstall-files.nsh"
  RMDir "$INSTDIR\locales"
  RMDir "$INSTDIR\resources"
  Delete "$INSTDIR\Uninstall.exe"
  DeleteRegKey HKCU "${UNINSTALL_KEY}"
  DeleteRegKey HKCU "Software\ZK DRIVE"
  RMDir "$INSTDIR"
SectionEnd
