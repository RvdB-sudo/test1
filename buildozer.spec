[app]
title = Mijn lijst
package.name = mijnlijst
package.domain = nl.mijnlijst
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3==3.13.2,hostpython3==3.13.2,kivy==2.3.1
orientation = portrait
fullscreen = 0

# Android build settings
android.api = 35
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
