Set sh = CreateObject("WScript.Shell")
d = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = d
sh.Run """" & d & "\..\venv\Scripts\pythonw.exe"" """ & d & "\test_ai2.py""", 0, False
