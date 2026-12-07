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
requirements = python3,kivy==2.3.0

# (str) Supported orientation (one of landscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET

# FIXED: was 33, now 34 to match NDK 28c
android.api = 34

# (int) Minimum API your APK will support
android.minapi = 21

# FIXED: was 25.2.9519653 (404 Not Found) -> 28c (what p4a wants now)
android.ndk = 28c

# FIXED: correct key + stable version, fixes aidl error
android.build_tools