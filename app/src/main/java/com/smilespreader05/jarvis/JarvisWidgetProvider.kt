package com.smilespreader05.jarvis

import android.content.Context
import androidx.compose.ui.graphics.Color
import androidx.glance.GlanceId
import androidx.glance.GlanceModifier
import androidx.glance.appwidget.GlanceAppWidget
import androidx.glance.appwidget.GlanceAppWidgetReceiver
import androidx.glance.appwidget.provideContent
import androidx.glance.background
import androidx.glance.layout.Column
import androidx.glance.layout.padding
import androidx.glance.text.Text
import androidx.glance.text.TextStyle
import androidx.glance.unit.ColorProvider
import androidx.compose.ui.unit.dp

class JarvisWidget : GlanceAppWidget() {
    override suspend fun provideGlance(context: Context, id: GlanceId) {
        provideContent {
            Column(
                modifier = GlanceModifier.background(Color(0xFF0A0E27)).padding(12.dp)
            ) {
                Text(
                    text = "JARVIS V5.0",
                    style = TextStyle(color = ColorProvider(Color(0xFF00E5FF)))
                )
                Text(
                    text = "Open app for HUD & Voice",
                    style = TextStyle(color = ColorProvider(Color(0xFFB2EBF2)))
                )
            }
        }
    }
}

class JarvisWidgetReceiver : GlanceAppWidgetReceiver() {
    override val glanceAppWidget: GlanceAppWidget = JarvisWidget()
}
