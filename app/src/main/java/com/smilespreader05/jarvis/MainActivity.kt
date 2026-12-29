package com.smilespreader05.jarvis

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
