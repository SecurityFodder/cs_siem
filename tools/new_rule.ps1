<#
.SYNOPSIS
    Generates a new Detection Code YAML file with a unique ID.
.DESCRIPTION
    Creates a new YAML file in the ../rules directory with foundational
    content, including a generated UUID.
.PARAMETER Name
    The display name of the detection rule.
.PARAMETER Filename
    Optional. The filename to use. If omitted, derived from Name.
.EXAMPLE
    .\new_rule.ps1 -Name "Suspicious PowerShell"
#>
[CmdletBinding()]
param (
  [Parameter(Mandatory = $true, HelpMessage = "Enter the detection rule name.")]
  [string]$Name,
  [string]$Filename
)

$ErrorActionPreference = "Stop"

if (-not $Filename) {
  # Sanitize name for filename
  $Filename = $Name -replace '[^a-zA-Z0-9_\-]', '_'
  $Filename = $Filename.ToLower() + ".yaml"
}

$Uuid = [guid]::NewGuid().ToString()

$Template = @"
name: "$Name"
unique_id: "$Uuid"
description: "Description of the detection."
severity: 3
status: "enabled"
tactic: "Execution"
technique: "Command and Scripting Interpreter"

search:
  filter: "event_simpleName=ProcessRollup2"
  lookback: "1h"
  outcome: "detection"
  trigger_mode: "schedule"

operation:
  schedule:
    definition: "0 * * * *"

notifications: []
"@

$Path = Join-Path -Path "$PSScriptRoot\..\rules" -ChildPath $Filename
$AbsolutePath = [System.IO.Path]::GetFullPath($Path)
Set-Content -Path $AbsolutePath -Value $Template -Encoding UTF8
Write-Host "Created new rule at $AbsolutePath with ID: $Uuid"
