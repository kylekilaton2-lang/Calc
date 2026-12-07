[app]

# (str) Title of your application
title = Calculator

# (str) Package name
package.name = calculator

# (str) Package domain (needed for android/ios packaging)
package.domain = org.test

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let the .pyc files out of the apk)
source.include_exts = py,png,jpg,kv,atlas

# (str) Version of your application
version = 0.1

# (list) Application requirements
# FIXED: pinned kivy to stable version
requirements = python3,kivy==2.3.0

# (str) Supported orientation (one of landscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK will support
android.minapi = 21

# FIXED: was 25b (invalid) -> real NDK version
android.ndk = 25.2.9519653

# FIXED: was android.build_tools (wrong key) -> correct key + stable version
# This fixes your aidl / build-tools;38.0.0rc1 error
android.build_tools_version = 34.0.0

# (list) The Android archs to build for
android.archs = arm64-v8a,armeabi-v7a

# (bool) If True, then automatically accept SDK license
android.accept_sdk_license = True

# (str) Android entry point, default is ok for Kivy-based app
# android.entrypoint = org.kivy.android.PythonActivity

# (str) Android app theme, default is ok for Kivy-based app
# android.apptheme = "@android:style/Theme.NoTitleBar"

# (str) Path to a custom icon
# NOTE: If you DON'T have icon.png in your repo, DELETE or comment this line
# or build will fail with "icon not found"
# icon.filename = %(source.dir)s/icon.png

# (str) Supported orientation
# android.orientation = portrait

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1

# (str) Path to build artifact storage, absolute or relative to spec file
# build_dir = ./.buildozer

# (str) Path to build output (i.e. .apk, .aab, .ipa) storage
# bin_dir = ./bin