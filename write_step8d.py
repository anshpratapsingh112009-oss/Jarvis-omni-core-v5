import os
os.makedirs("app/src/main/res/layout", exist_ok=True)

widget = r'''package com.smilespreader05.jarvis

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
'''
open("app/src/main/java/com/smilespreader05/jarvis/JarvisWidgetProvider.kt", "w", encoding="utf-8").write(widget)

xml_info = '''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="110dp"
    android:minHeight="40dp"
    android:updatePeriodMillis="1800000"
    android:initialLayout="@layout/jarvis_widget_loading"
    android:resizeMode="horizontal|vertical"
    android:widgetCategory="home_screen" />
'''
open("app/src/main/res/xml/jarvis_widget_info.xml", "w", encoding="utf-8").write(xml_info)

loading = '''<?xml version="1.0" encoding="utf-8"?>
<TextView xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#0A0E27"
    android:text="JARVIS"
    android:textColor="#00E5FF"
    android:gravity="center" />
'''
open("app/src/main/res/layout/jarvis_widget_loading.xml", "w", encoding="utf-8").write(loading)
print("wrote Glance widget + XML")
