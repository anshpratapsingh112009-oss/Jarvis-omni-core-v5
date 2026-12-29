path = "app/src/main/AndroidManifest.xml"
with open(path, "r", encoding="utf-8") as f:
    s = f.read()

if "JarvisHudService" not in s:
    svc = '''        <service
            android:name=".JarvisHudService"
            android:exported="false"
            android:foregroundServiceType="specialUse">
            <property
                android:name="android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE"
                android:value="Floating Arc Reactor HUD overlay" />
        </service>

'''
    s = s.replace("    </application>", svc + "    </application>")
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("manifest updated with JarvisHudService")
else:
    print("manifest already has JarvisHudService")
