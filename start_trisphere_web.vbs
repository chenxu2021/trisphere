' Trisphere Web Server Auto-Start (hidden console)
Dim WshShell
Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c cd /d C:\Users\payne.xu.chen\Desktop\Trisphere && python -m trisphere web --port 8000", 0, False
