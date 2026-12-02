# Crée UNE tâche Windows gratuite qui lance chaque matin la routine déterministe
# (calendrier, audit chiffré, contrôle qualité, monétisation, rapport, tableau de bord, sauvegarde).
# Aucun appel à Claude, aucune API, aucune publication. Supprimer : Unregister-ScheduledTask SocialAI-Quotidien
param([string]$Heure = "08:00")
$root = Split-Path $PSScriptRoot -Parent
$py = Get-Command py -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python -ErrorAction SilentlyContinue }
if (-not $py) { throw "Python introuvable (winget install Python.Python.3.12)" }
$action  = New-ScheduledTaskAction -Execute $py.Source -Argument "socialai.py quotidien" -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Daily -At $Heure
$set     = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
Register-ScheduledTask -TaskName "SocialAI-Quotidien" -Action $action -Trigger $trigger -Settings $set -Description "SocialAI routine locale" -Force
Write-Host "Tâche SocialAI-Quotidien créée ($Heure). Vérifier : Planificateur de tâches > Bibliothèque."
