path = "app/src/main/AndroidManifest.xml"
with open(path, "r", encoding="utf-8") as f:
    s = f.read()

if "JarvisVoiceService" in s:
    print("service already declared")
else:
    svc = '''        <service
            android:name=".JarvisVoiceService"
            android:exported="false"
            android:foregroundServiceType="microphone" />

'''
    if "    </application>" in s:
        s = s.replace("    </application>", svc + "    </application>")
    else:
        s = s.replace("</application>", svc + "</application>")
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("added JarvisVoiceService to manifest")
