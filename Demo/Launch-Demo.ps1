[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$EngineRoot,
    [ValidateSet('Editor','Game')][string]$Mode='Editor',
    [ValidateSet('Gallery','LightLab','OpticsLab')][string]$Scene='Gallery',
    [ValidateRange(640,7680)][int]$Width=1280,
    [ValidateRange(360,4320)][int]$Height=720
)
$ErrorActionPreference='Stop'
$exe=Join-Path (Resolve-Path -LiteralPath $EngineRoot).Path 'Engine\Binaries\Win64\UnrealEditor.exe'
$project=Join-Path $PSScriptRoot 'CelLitDemo.uproject'
if(!(Test-Path -LiteralPath $exe -PathType Leaf)){throw 'Build the required CelLit source editor first.'}
if(!(Test-Path -LiteralPath $project -PathType Leaf)){throw 'Demo project missing.'}
$argsList=@($project,"/Game/CelLitDemo/Maps/L_$Scene",'-d3d12','-sm6','-NoLiveCoding','-NoSourceControl')
if($Mode -eq 'Game'){$argsList+=@('-game','-windowed',"-ResX=$Width","-ResY=$Height")}
& $exe @argsList
exit $LASTEXITCODE