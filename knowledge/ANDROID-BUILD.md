# Android build of Primordial Paradox (ANDROID-1)

Status: BLOCKED at the licence gate. The Android target is not licensed on this machine.
Investigated 2026-10-27, card t_8fcd98cf.

## The one fact that decides the card

The GameMaker Android export is NOT available under the current licence. The asset
compiler refuses to build for Android with a permission error, while a Windows build of
the same project succeeds. Until Nayil logs into the GameMaker LTS 2026 IDE (or the
account gains the Android entitlement), no Android APK can be produced, so this card's
build step cannot run.

## Licence determination (measured, not guessed)

The machine runs GameMaker LTS 2026 in an unregistered, free state:

- The licence user folder is `C:\Users\naran\AppData\Roaming\GameMakerStudio2-LTS2026`
  and its only user is the pre-login default `unknownUser_unknownUserID`. There is no
  `licence.plist` and no `local_settings.json` anywhere under the Roaming or ProgramData
  GameMaker folders.
- The installed runtime `runtime-2026.0.0.23` has only these modules in its receipt.json:
  base, base-module-windows-x64, operagx, windows. There is no `android` module.
- The GameMaker manual states the free modules are the current development platform
  (Windows) plus OperaGX; every other target, including Android, requires a licence.

Two Igor runs prove it. Same project, same /uf and /rp, only the platform changed.

Windows control (succeeds):

    Igor.exe /uf="C:/Users/naran/AppData/Roaming/GameMakerStudio2-LTS2026" /rp=".../runtime-2026.0.0.23" /project=".../game/PrimordialParadox.yyp" /config=Default -- Windows Compile
    -> exit 0, "Igor complete." (Stats : GMA : sc=907, ob=4, ro=4)

Android probe (fails at the licence check):

    Igor.exe /uf=... /rp=... /project=... /config=Default -- Android Compile
    -> exit 1:
       Reason Code - 0000002A
       Permission Error : Unable to obtain permission to execute

`0000002A` with "Unable to obtain permission to execute" is the licence permission
denial for the requested target module. It is not the "Local platform" red herring
documented in tools/run.ps1: the platform name here is the correct `Android`.

## What Nayil must do (his step, never ours)

1. Open GameMaker LTS 2026 once (`C:\Program Files\GameMaker-LTS2026\GameMaker-LTS2026.exe`)
   and log in with his account.
2. Confirm the Android export is covered. The free GameMaker tier includes Android for
   non-commercial use; a paid Indie/Professional licence covers commercial Android.
3. Close the IDE. The next `Igor Runtime Install` (or the IDE's own runtime update) will
   then fetch the `android` module into the runtime.

After that login, this card resumes. No Android SDK, NDK or licence prompt is accepted by
any agent; the login and any licence terms are Nayil's to accept.

## Toolchain inventory (as it stands now)

GameMaker:
- IDE and runtime: LTS 2026.0, version 2026.0.0.23.
- Igor: `C:\ProgramData\GameMakerStudio2-LTS2026\Cache\runtimes\runtime-2026.0.0.23\bin\igor\windows\x64\Igor.exe`

Android SDK (`D:\Android\sdk`), set up by an earlier remote-client job:
- build-tools: 35.0.0 present. GameMaker LTS 2026.0 documents build-tools 34.0.0
  (Gradle 8.5 supports 34, not 35), so 34.0.0 is the missing build-tools.
- platforms: android-35 present (matches the documented compile/target API 35).
- platform-tools: 37.0.1 present.
- cmdline-tools: latest.
- NDK: MISSING. GameMaker LTS 2026.0 documents NDK 27.0.12077973. This is required for
  YYC and is the largest gap.

JDK 17:
- `D:\Android\jdk-17`, Temurin 17.0.20.1 (Eclipse Adoptium), present and working.

Gradle:
- `D:\Android\gradle-home` holds a downloaded Gradle 8.9 distribution from the unrelated
  remote-client build. GameMaker's Android build uses its own bundled Gradle wrapper
  (plugin 8.5) and does not use this Gradle directly.

Signing:
- Standard debug keystore present at `D:\Android\.android\debug.keystore` and
  `C:\Users\naran\.android\debug.keystore` (androiddebugkey). Ready for the debug-signed
  APK this card asks for.

## Required SDKs source

Per the GameMaker Wiki Required SDKs for 2026.0 (Android GMS2 guide):
- Android SDK Platform 35, Build-Tools 34.0.0, NDK 27.0.12077973, Platform-Tools 35.0.2+,
  Gradle plugin 8.5.
Cited: github.com/YoYoGames/GameMaker-Bugs/wiki/Android-GMS2 and the 2026.0 Required SDKs
page it links to.

## Build rules carried forward

When the licence exists and a build runs, the card's rules apply and are not yet exercised:
- free commit memory (Win32_OperatingSystem FreeVirtualMemory) at least 3 GB before building
- Gradle capped at -Xmx1536m and compile jobs at 2
- no build while Nayil is at the keyboard (3 minutes idle, same as manager/guard/idle_gate.py)
- nothing installed on C:, all SDK/NDK/cache under D:\Android
- arm64-v8a only, release config, debug keystore, versionCode = commit count, versionName = short commit id
