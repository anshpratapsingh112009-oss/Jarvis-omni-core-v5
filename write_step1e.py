files = {}

files["app/src/main/java/com/smilespreader05/jarvis/JarvisApp.kt"] = '''package com.smilespreader05.jarvis
import android.app.Application
class JarvisApp : Application() {
    override fun onCreate() { super.onCreate() }
}
'''

files["app/src/main/java/com/smilespreader05/jarvis/MainActivity.kt"] = '''package com.smilespreader05.jarvis

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(
                background = Color(0xFF0A0E27),
                surface = Color(0xFF111631),
                primary = Color(0xFF00E5FF)
            )) {
                Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text("STARK OMNI-CORE V5.0 — Bootstrapping",
                        color = Color(0xFF00E5FF))
                }
            }
        }
    }
}
'''

files[".github/workflows/build.yml"] = '''name: Build APK

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.11.1'
      - name: Build Debug APK
        run: gradle assembleDebug --stacktrace --no-daemon
      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: jarvis-debug-apk
          path: app/build/outputs/apk/debug/app-debug.apk
          retention-days: 30
'''

for name, content in files.items():
    with open(name, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)
