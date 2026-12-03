# SocialAI : commandes simples pour Windows 11 (aucune installation hors Python gratuit).
param([Parameter(Position=0)][string]$Commande = "AIDE", [Parameter(ValueFromRemainingArguments=$true)]$Reste)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = Get-Command py -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python -ErrorAction SilentlyContinue }
if (-not $py) { Write-Host "Python introuvable. Installer gratuitement : winget install Python.Python.3.12" -ForegroundColor Yellow; exit 1 }
$map = @{ AUDIT="audit"; PRODUCTION="production"; RAPPORT="rapport"; CALENDRIER="calendrier"; MONETISATION="monetisation";
          NOUVEAU_COMPTE="nouveau_compte"; CONTROLE_QUALITE="controle_qualite"; SYNCHRONISATION="synchronisation";
          VALIDER="valider"; PUBLIE="publie"; SAUVEGARDE="sauvegarde"; DASHBOARD="dashboard"; QUOTIDIEN="quotidien" }
$c = $Commande.ToUpper()
if (-not $map.ContainsKey($c)) { Write-Host "Commandes : $($map.Keys -join ', ')"; exit 0 }
& $py.Source socialai.py $map[$c] @Reste
if ($c -in "RAPPORT","DASHBOARD","QUOTIDIEN") { Start-Process (Join-Path $PSScriptRoot "dashboard\index.html") }
