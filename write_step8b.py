content = r'''package com.smilespreader05.jarvis

import android.content.Context
import android.content.Intent
import androidx.core.content.ContextCompat
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import androidx.work.workDataOf
import java.util.concurrent.TimeUnit

class RoutineWorker(ctx: Context, params: WorkerParameters) : Worker(ctx, params) {
    override fun doWork(): Result {
        val msg = inputData.getString("message") ?: "JARVIS Routine Reminder"
        val intent = Intent(applicationContext, JarvisVoiceService::class.java)
            .setAction(JarvisVoiceService.ACTION_TEXT)
            .putExtra("text", msg)
        return try {
            ContextCompat.startForegroundService(applicationContext, intent)
            Result.success()
        } catch (_: Exception) {
            Result.retry()
        }
    }
}

object RoutineScheduler {
    fun schedule(context: Context, delaySeconds: Long, intervalMinutes: Long, message: String): String {
        val data = workDataOf("message" to message)
        return if (intervalMinutes >= 15L) {
            val req = PeriodicWorkRequestBuilder<RoutineWorker>(intervalMinutes, TimeUnit.MINUTES)
                .setInputData(data)
                .build()
            WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                "jarvis_routine_${message.hashCode()}",
                ExistingPeriodicWorkPolicy.REPLACE,
                req
            )
            "Repeating routine every ${intervalMinutes}m: $message"
        } else {
            val delay = if (delaySeconds > 0) delaySeconds else 5L
            val req = OneTimeWorkRequestBuilder<RoutineWorker>()
                .setInitialDelay(delay, TimeUnit.SECONDS)
                .setInputData(data)
                .build()
            WorkManager.getInstance(context).enqueue(req)
            "One-time routine scheduled in ${delay}s: $message"
        }
    }
}
'''
open("app/src/main/java/com/smilespreader05/jarvis/RoutineWorker.kt", "w", encoding="utf-8").write(content)
print("wrote RoutineWorker.kt")
