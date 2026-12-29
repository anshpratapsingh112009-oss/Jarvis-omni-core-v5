files = {}

files["app/src/main/res/xml/accessibility_service_config.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"
    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowContentChanged"
    android:accessibilityFeedbackType="feedbackGeneric"
    android:accessibilityFlags="flagDefault|flagRetrieveInteractiveWindows|flagReportViewIds"
    android:canRetrieveWindowContent="true"
    android:canPerformGestures="true"
    android:notificationTimeout="100"
    android:description="@string/accessibility_desc" />
'''

files["app/src/main/res/values/strings.xml"] = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">JARVIS</string>
    <string name="accessibility_desc">JARVIS Ghost Automation: enables hands-free scrolling, smart screen-text auto-click, and WhatsApp auto-sender.</string>
</resources>
'''

for name, content in files.items():
    with open(name, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)

manifest_path = "app/src/main/AndroidManifest.xml"
with open(manifest_path, "r", encoding="utf-8") as f:
    s = f.read()

if "JarvisAccessibilityService" not in s:
    svc = '''        <service
            android:name=".JarvisAccessibilityService"
            android:exported="true"
            android:label="JARVIS Ghost Automation"
            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE">
            <intent-filter>
                <action android:name="android.accessibilityservice.AccessibilityService" />
            </intent-filter>
            <meta-data
                android:name="android.accessibilityservice"
                android:resource="@xml/accessibility_service_config" />
        </service>

'''
    s = s.replace("    </application>", svc + "    </application>")
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(s)
    print("manifest updated with JarvisAccessibilityService")
else:
    print("JarvisAccessibilityService already in manifest")
