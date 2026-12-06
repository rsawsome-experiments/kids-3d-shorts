# Registers a Windows Scheduled Task to run YT Shorts 3D Automation daily at 4:00 PM.
# -WakeToRun wakes the PC from Sleep at 4:00 PM.
# -StartWhenAvailable runs immediately when the PC turns on if it was completely shut down at 4:00 PM.
$Action = New-ScheduledTaskAction -Execute "D:\yt\.venv\Scripts\python.exe" -Argument "D:\yt\run_daily.py" -WorkingDirectory "D:\yt"
$Trigger = New-ScheduledTaskTrigger -Daily -At 4:00PM
$Settings = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "YTShorts3D_Daily4PM" -Action $Action -Trigger $Trigger -Settings $Settings -Description "Daily 4 PM Kids 3D YouTube Shorts generator" -Force
Write-Host "Scheduled daily Kids 3D reel automation at 4:00 PM (with WakeToRun + StartWhenAvailable)!"
