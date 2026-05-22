# Pokretanje FastAPI backend-a
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
Set-Location "$PSScriptRoot\backend"
uv run fastapi run app/main.py --port 8001
