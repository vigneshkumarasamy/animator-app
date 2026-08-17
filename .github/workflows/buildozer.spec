[app]
title = Animator
package.name = animator
package.domain = org.offline.animator
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,onnx,gguf,wav
version = 1.0.0
requirements = python3,kivy,numpy,opencv,requests,urllib3

orientation = portrait
fullscreen = 0
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

android.archs = arm64-v8a
android.allow_backup = True
android.api = 33
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
