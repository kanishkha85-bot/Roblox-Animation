$ErrorActionPreference = "Continue"
$logFile = Join-Path $PSScriptRoot "overnight_render.log"

$parts = @(
    "s1_yesterday_p1", "s1_yesterday_p2", "s1_yesterday_p3", "s1_yesterday_p4", "s1_yesterday_p5", "s1_yesterday_p6", "s1_yesterday_p7",
    "s2_rich_secret_p1", "s2_rich_secret_p2", "s2_rich_secret_p3", "s2_rich_secret_p4", "s2_rich_secret_p5", "s2_rich_secret_p6", "s2_rich_secret_p7",
    "s3_school_333_p1", "s3_school_333_p2", "s3_school_333_p3", "s3_school_333_p4", "s3_school_333_p5", "s3_school_333_p6", "s3_school_333_p7"
)

"=== Overnight render started at $(Get-Date) ===" | Tee-Object -FilePath $logFile -Append

for ($i = 0; $i -lt $parts.Count; $i++) {
    $part = $parts[$i]
    $clipDir = Join-Path $PSScriptRoot "bounce\clips\$part"
    $outMp4 = Join-Path $clipDir "out.mp4"

    if (Test-Path $outMp4) {
        "[$(Get-Date)] SKIP $part (out.mp4 already exists)" | Tee-Object -FilePath $logFile -Append
        continue
    }

    "[$(Get-Date)] START ($($i+1)/$($parts.Count)) $part" | Tee-Object -FilePath $logFile -Append
    python bounce\tools\story_render.py $clipDir --res 540x960 --samples 8 --jobs 1 2>&1 | Tee-Object -FilePath $logFile -Append

    if (Test-Path $outMp4) {
        "[$(Get-Date)] DONE $part -> $outMp4" | Tee-Object -FilePath $logFile -Append
    } else {
        "[$(Get-Date)] FAILED $part (no out.mp4)" | Tee-Object -FilePath $logFile -Append
    }

    if ($i -lt ($parts.Count - 1)) {
        "[$(Get-Date)] Resting 180 seconds before next part..." | Tee-Object -FilePath $logFile -Append
        Start-Sleep -Seconds 180
    }
}

"=== Overnight render finished at $(Get-Date) ===" | Tee-Object -FilePath $logFile -Append
