# PowerShell script to create Django service structure
param($ServiceName)

$snake = $ServiceName.Replace('-', '_')

# Create directories
New-Item -ItemType Directory -Force -Path "$ServiceName\app\migrations"
New-Item -ItemType Directory -Force -Path "$ServiceName\$snake"

# Create empty __init__ files
@("$ServiceName\app\__init__.py", 
  "$ServiceName\app\migrations\__init__.py",
  "$ServiceName\$snake\__init__.py") | ForEach-Object {
    New-Item -ItemType File -Force -Path $_ | Out-Null
}

Write-Host "Created structure for $ServiceName"
