' Vidyanti Desktop Shortcut Creator
' This script creates a desktop shortcut for Vidyanti

Set WshShell = CreateObject("WScript.Shell")
Set oMyShortCut = WshShell.CreateShortcut(WshShell.SpecialFolders("Desktop") & "\Vidyanti.lnk")

' Get current directory
strCurrentDir = Replace(WScript.ScriptFullName, WScript.ScriptName, "")

' Set shortcut properties
oMyShortCut.TargetPath = strCurrentDir & "Start_Vidyanti.bat"
oMyShortCut.WorkingDirectory = strCurrentDir
oMyShortCut.Description = "Vidyanti - AI assisted tool for Teachers"
oMyShortCut.IconLocation = "shell32.dll,13"

' Save shortcut
oMyShortCut.Save

' Show success message
WScript.Echo "✅ Desktop shortcut created successfully!" & vbCrLf & vbCrLf & "You can now start Vidyanti from your desktop."