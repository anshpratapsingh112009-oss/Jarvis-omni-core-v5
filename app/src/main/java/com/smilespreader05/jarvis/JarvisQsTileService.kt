package com.smilespreader05.jarvis

import android.content.Intent
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService
import androidx.core.content.ContextCompat

class JarvisQsTileService : TileService() {
    override fun onClick() {
        super.onClick()
        try {
            val i = Intent(this, JarvisHudService::class.java)
            ContextCompat.startForegroundService(this, i)
        } catch (_: Exception) {}
    }

    override fun onStartListening() {
        super.onStartListening()
        qsTile?.state = Tile.STATE_ACTIVE
        qsTile?.updateTile()
    }
}
