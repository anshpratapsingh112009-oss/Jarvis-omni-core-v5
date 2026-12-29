package com.smilespreader05.jarvis

object AegisGuard {
    data class Verdict(val blocked: Boolean, val severity: String = "SAFE", val reason: String = "")

    private val destructivePatterns = listOf(
        Regex("""rm\s+-rf\s+/(\s|$|\*)""", RegexOption.IGNORE_CASE),
        Regex("""rm\s+-rf\s+--no-preserve-root""", RegexOption.IGNORE_CASE),
        Regex("""mkfs\.\w+""", RegexOption.IGNORE_CASE),
        Regex("""dd\s+if=.*of=/dev/""", RegexOption.IGNORE_CASE),
        Regex(""":\(\)\s*\{\s*:\|:&\s*\};:"""),
        Regex("""(curl|wget).*\|\s*(sh|bash)""", RegexOption.IGNORE_CASE)
    )

    private val phishingKeywords = listOf(
        "kyc update", "kyc expire", "fake kyc", "lottery winner",
        "free recharge", "bank blocked", "urgent apk", "install apk",
        "update apk now", "claim prize", "pan card blocked"
    )

    fun inspectCommand(raw: String): Verdict {
        val text = raw.trim()
        if (text.isEmpty()) return Verdict(false)
        for (p in destructivePatterns) {
            if (p.containsMatchIn(text)) {
                return Verdict(true, "CRITICAL", "Destructive shell command blocked by Aegis")
            }
        }
        val lower = text.lowercase()
        if (lower.contains(".apk") && phishingKeywords.any { lower.contains(it) }) {
            return Verdict(true, "HIGH", "Suspicious APK / KYC scam blocked")
        }
        return Verdict(false)
    }

    fun inspectUrl(url: String): Verdict {
        val u = url.trim().lowercase()
        if (u.isEmpty()) return Verdict(false)
        var risk = 0
        val reasons = mutableListOf<String>()
        if (u.contains(".apk")) { risk += 3; reasons.add("APK link") }
        if (Regex("""\d{1,3}(\.\d{1,3}){3}""").containsMatchIn(u)) { risk += 2; reasons.add("Raw IP URL") }
        if (u.contains("bit.ly") || u.contains("tinyurl") || u.contains("t.co/")) { risk += 1; reasons.add("Short URL") }
        if (phishingKeywords.any { u.contains(it) }) { risk += 3; reasons.add("Phishing words") }
        return if (risk >= 3) Verdict(true, if (risk >= 5) "CRITICAL" else "HIGH", reasons.joinToString(", "))
        else Verdict(false, "SAFE", reasons.joinToString(", "))
    }
}
