mp = "app/src/main/AndroidManifest.xml"
s = open(mp, encoding="utf-8").read()

add = '''        <service
            android:name=".JarvisQsTileService"
            android:exported="true"
            android:icon="@android:drawable/ic_menu_compass"
            android:label="JARVIS HUD"
            android:permission="android.permission.BIND_QUICK_SETTINGS_TILE">
            <intent-filter>
                <action android:name="android.service.quicksettings.action.QS_TILE" />
            </intent-filter>
        </service>

        <receiver
            android:name=".JarvisWidgetReceiver"
            android:exported="true"
            android:label="JARVIS Widget">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data
                android:name="android.appwidget.provider"
                android:resource="@xml/jarvis_widget_info" />
        </receiver>

'''
if "JarvisQsTileService" not in s:
    s = s.replace("    </application>", add + "    </application>")
    open(mp, "w", encoding="utf-8").write(s)
    print("manifest updated with Tile + Widget")
else:
    print("manifest already has Tile/Widget")
