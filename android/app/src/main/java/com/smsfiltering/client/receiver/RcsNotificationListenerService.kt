package com.smsfiltering.client.receiver

import android.app.Notification
import android.content.Intent
import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification
import android.util.Log
import com.smsfiltering.client.data.local.AppDatabase
import com.smsfiltering.client.data.remote.ApiClient
import com.smsfiltering.client.data.repository.KeywordRepository
import com.smsfiltering.client.data.repository.SenderRepository
import com.smsfiltering.client.filtering.SmsClassifier
import com.smsfiltering.client.filtering.SmsFilterEngine
import com.smsfiltering.client.notification.NotificationHelper
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import java.util.concurrent.ConcurrentHashMap

/**
 * Samsung Messages ve Google Messages üzerinden gelen RCS (Sohbet) mesajlarını
 * bildirim katmanından yakalayarak kademeli SMS karar hattından geçirir.
 *
 * Android işletim sistemi RCS mesajlarında Telephony.SMS_RECEIVED broadcast'i
 * yayınlamadığı için, bu servis yalnızca mesajlaşma uygulamalarının bildirimlerini
 * dinler ve SMS_RECEIVED ile çift işlemeyi 12 saniyelik özet (dedup) önbelleğiyle engeller.
 */
class RcsNotificationListenerService : NotificationListenerService() {

    companion object {
        private const val TAG = "RcsNotifListener"
        private const val DEDUP_WINDOW_MS = 12_000L

        private val MESSAGING_PACKAGES = setOf(
            "com.samsung.android.messaging",
            "com.google.android.apps.messaging"
        )

        // Kısa süreli çift işleme önleyici (SMS_RECEIVED + Bildirim çakışması için)
        private val recentProcessed = ConcurrentHashMap<String, Long>()

        fun markProcessed(body: String) {
            val key = body.trim().lowercase()
            if (key.isEmpty()) return
            val now = System.currentTimeMillis()
            recentProcessed[key] = now
            // Eski kayıtları temizle
            recentProcessed.entries.removeIf { now - it.value > DEDUP_WINDOW_MS }
        }

        fun wasRecentlyProcessed(body: String): Boolean {
            val key = body.trim().lowercase()
            if (key.isEmpty()) return true
            val now = System.currentTimeMillis()
            val prev = recentProcessed[key] ?: return false
            return (now - prev) <= DEDUP_WINDOW_MS
        }
    }

    private val scope = CoroutineScope(Dispatchers.IO + SupervisorJob())

    override fun onNotificationPosted(sbn: StatusBarNotification?) {
        if (sbn == null) return
        val pkg = sbn.packageName ?: return
        if (pkg !in MESSAGING_PACKAGES) return
        if (sbn.isOngoing) return

        val extras = sbn.notification?.extras ?: return
        val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString()?.trim().orEmpty()
        val bigText = extras.getCharSequence(Notification.EXTRA_BIG_TEXT)?.toString()?.trim()
        val text = (if (!bigText.isNullOrBlank()) bigText else extras.getCharSequence(Notification.EXTRA_TEXT)?.toString()?.trim()).orEmpty()

        if (title.isBlank() || text.isBlank()) return
        // Grup özeti ("2 yeni mesaj" vb.) bildirimlerini atla
        if (sbn.notification.flags and Notification.FLAG_GROUP_SUMMARY != 0) return

        // Zaten SmsReceiver veya önceki bildirim tarafından işlendiyse tekrarlama
        if (wasRecentlyProcessed(text)) {
            Log.d(TAG, "Mesaj zaten işlendi, atlanıyor.")
            return
        }
        markProcessed(text)

        scope.launch {
            try {
                val appContext = applicationContext
                val database = AppDatabase.getInstance(appContext)
                val filterEngine = SmsFilterEngine(
                    database = database,
                    keywordRepository = KeywordRepository(ApiClient.createService(), database),
                    senderRepository = SenderRepository(ApiClient.createService(), database),
                    classifier = runCatching { SmsClassifier.getInstance(appContext) }.getOrNull()
                )

                val result = filterEngine.filterSms(
                    sender = title,
                    body = text,
                    useOnlineSenderLookup = true,
                    saveToDatabase = true
                )

                Log.i(TAG, "RCS/Bildirim mesajı işlendi: Karar=${result.decision}, Skor=${result.riskScore}, ModelP=${result.modelSpamProbability}")

                val messageId = runCatching {
                    database.filteredMessageDao().getAllMessages().firstOrNull { msg ->
                        msg.sender == result.sender && msg.body == result.body
                    }?.id ?: -1L
                }.getOrDefault(-1L)

                val deepLinkIntent = runCatching {
                    Intent(appContext, Class.forName("com.smsfiltering.client.MainActivity")).apply {
                        action = NotificationHelper.ACTION_OPEN_MESSAGE_DETAIL
                        putExtra(NotificationHelper.EXTRA_MESSAGE_ID, messageId)
                        addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                    }
                }.getOrNull()

                NotificationHelper.showDecisionNotification(appContext, result, targetIntent = deepLinkIntent)
            } catch (e: Exception) {
                Log.e(TAG, "RCS mesajı işlenirken hata oluştu", e)
            }
        }
    }
}
