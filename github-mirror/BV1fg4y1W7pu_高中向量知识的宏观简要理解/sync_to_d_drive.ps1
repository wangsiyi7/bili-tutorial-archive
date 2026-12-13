<#
.SYNOPSIS
    Download BV1fg4y1W7pu ("高中向量知识的宏观、简要理解") directly into Windows D:\ drive.
#>
param(
    [string]$TargetDir = "D:\Bilibili_Tutorials\BV1fg4y1W7pu_高中向量知识的宏观简要理解"
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null

Write-Host "==> Target local directory: $TargetDir" -ForegroundColor Cyan

# Copy mirror metadata and notes alongside the video
Copy-Item -Path (Join-Path $PSScriptRoot "metadata.json") -Destination $TargetDir -Force
Copy-Item -Path (Join-Path $PSScriptRoot "README.md") -Destination $TargetDir -Force
Copy-Item -Path (Join-Path $PSScriptRoot "notes.md") -Destination $TargetDir -Force
if (Test-Path (Join-Path $PSScriptRoot "cover.jpg")) {
    Copy-Item -Path (Join-Path $PSScriptRoot "cover.jpg") -Destination $TargetDir -Force
}

if (-not (Get-Command yt-dlp -ErrorAction SilentlyContinue)) {
    Write-Host "yt-dlp not found. Install via: pip install yt-dlp (and ensure ffmpeg is installed)." -ForegroundColor Yellow
    exit 1
}

yt-dlp `
    -f "30064+30280/bestvideo[ext=mp4]+bestaudio[ext=m4a]/best" `
    --merge-output-format mp4 `
    --write-subs --write-auto-subs --sub-langs "zh-CN,zh-Hans,ai-zh,en" --convert-subs srt `
    --output (Join-Path $TargetDir "%(upload_date>%Y-%m-%d)s_%(id)s_%(title)s.%(ext)s") `
    "https://www.bilibili.com/video/BV1fg4y1W7pu/"

Write-Host "==> Download complete: $TargetDir" -ForegroundColor Green
