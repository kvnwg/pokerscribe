# The play table on a Windows PC. Started by play_windows.cmd in PokerScribe's folder:
#
#   .\play_windows.cmd              sets up what is missing (the first time 15 to 30 minutes), then opens the table
#   .\play_windows.cmd -Bot FILE    plays with this strategy file; its folder "tables" lies beside it
#   .\play_windows.cmd -Again       builds the engine part again, after an update of PokerScribe
#   .\play_windows.cmd -NewBot      makes the small bot again
#   .\play_windows.cmd -SetupOnly   doesn't open the table
#
# It does here what setup_mac.sh (only what the table needs), setup_engine.sh, make_bot.sh and run_mac.sh --play do
# on a Mac. Plain ASCII, and nothing newer than the PowerShell 5.1 that Windows brings.
param(
    [string]$Bot = "",
    [string]$Against = "",
    [string]$Rounds = "",
    [switch]$Again,
    [switch]$NewBot,
    [switch]$SetupOnly
)
Set-StrictMode -Version 2
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..\..")
$env:PYTHONUTF8 = "1"

$venv = Join-Path (Get-Location) ".venv\Scripts\python.exe"
# This kind of Rust brings its own linker, so nobody needs Visual Studio's build tools (several GB).
$kind = "stable-x86_64-pc-windows-gnu"

function Stop-Here([string[]]$lines) {
    Write-Host ""
    $lines | ForEach-Object { Write-Host $_ }
    exit 1
}

# Whether a Python runs this line without an error. It says nothing itself.
function Test-Line([string]$python, [string]$line) {
    if (-not (Test-Path $python)) { return $false }
    $ErrorActionPreference = "SilentlyContinue"
    & $python -c $line 2>$null | Out-Null
    return $LASTEXITCODE -eq 0
}

# A 64-bit Python 3.10 to 3.14: the one that is found by its name, or one that is only in Windows' list of programs, as
# right after its installation. PySide6 has no installer for newer ones yet.
function Find-Python {
    $all = @(Get-Command python.exe -All -ErrorAction SilentlyContinue | ForEach-Object { $_.Source })
    foreach ($version in "3.13", "3.12", "3.14", "3.11", "3.10") {
        foreach ($root in "HKCU:", "HKLM:") {
            $key = Get-Item "$root\Software\Python\PythonCore\$version\InstallPath" -ErrorAction SilentlyContinue
            if ($key -and $key.GetValue("ExecutablePath")) { $all += $key.GetValue("ExecutablePath") }
        }
    }
    foreach ($python in $all) {
        if (Test-Line $python "import sys, struct, venv; sys.exit(not ((3, 10) <= sys.version_info[:2] <= (3, 14) and struct.calcsize('P') == 8))") {
            return $python
        }
    }
    return $null
}

function Find-Rustup {
    $found = Get-Command rustup.exe -ErrorAction SilentlyContinue
    if ($found) { return $found.Source }
    $folder = $env:CARGO_HOME
    if (-not $folder) { $folder = Join-Path $env:USERPROFILE ".cargo" }
    $rustup = Join-Path $folder "bin\rustup.exe"  # a fresh installation is found by its name in a new window only
    if (Test-Path $rustup) { return $rustup }
    return $null
}

function Test-Disk([int]$needed, [string]$folder) {
    $free = [math]::Floor((New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($folder))).AvailableFreeSpace / 1e9)
    if ($free -lt $needed) {
        Stop-Here "This needs about $needed GB of free disk while it works, and there is less than that ($free GB) on $([IO.Path]::GetPathRoot($folder))"
    }
}

# Windows deletes no file that a program still reads: then this waits until the table is closed.
function Remove-Free([string]$file, [string]$what) {
    $said = $false
    while (Test-Path -LiteralPath $file) {
        try { Remove-Item -Force -LiteralPath $file } catch {
            if (-not $said) { Write-Host "$what is ready, but a table still uses the old one. Close the table: this goes on by itself." }
            $said = $true
            Start-Sleep 2
        }
    }
}

# ----- what is there, and what is missing -----

if ($Bot -and -not (Test-Path -LiteralPath $Bot.Split("?")[0])) { Stop-Here "The strategy file isn't there: $($Bot.Split("?")[0])" }

$place = Join-Path $env:APPDATA "PokerScribe"  # as app/config/settings.py has it
if ($env:POKERSCRIBE_HOME) { $place = $env:POKERSCRIBE_HOME }
$place = Join-Path $place "bot"

$needPackages = -not (Test-Line $venv "import PySide6.QtWidgets")
$needEngine = $needPackages -or $Again -or -not (Test-Line $venv "import pokerscribe_engine as p; assert p.PLAY_TABLE >= 3")
# No small bot is made for somebody who plays with another file.
$chosen = $Bot
if (-not $chosen -and (Test-Path "$place\..\play_table.json")) {
    try { $chosen = (Get-Content -Raw -Encoding UTF8 "$place\..\play_table.json" | ConvertFrom-Json).strategy } catch { }
}
$needBot = $NewBot -or (-not $chosen -and -not (Test-Path "$place\strategy.bps"))

$python = $null
$missing = @()
if ($needPackages) {
    $python = Find-Python
    if (-not $python) {
        $missing += "", "Python 3.10 to 3.14, 64-bit. This line installs it:", "", "winget install -e --id Python.Python.3.13"
    }
}
$rustup = $null
if ($needEngine -or $needBot) {
    $rustup = Find-Rustup
    if (-not $rustup) {
        $missing += "", "Rust, the language the engine is written in (free, about 1 GB). This line installs it:", "",
            "winget install -e --id Rustlang.Rustup --override `"-y --profile minimal --default-host x86_64-pc-windows-gnu`""
    }
}
if ($missing) { Stop-Here (@("Something is missing. Install it, then start this again.") + $missing) }

# ----- the Python environment -----

if ($needPackages) {
    Test-Disk 1 (Get-Location).Path
    Write-Host "Setting up Python for the table (about a minute)."
    & $python -m venv --clear .venv
    if ($LASTEXITCODE) { Stop-Here "The Python environment could not be made. The lines above say why." }
    # The one package the table needs. The rest of requirements.txt is for reading a screen.
    $qt = @(Get-Content requirements.txt | Where-Object { $_ -match "^PySide6" })
    & $venv -m pip install --quiet --disable-pip-version-check $qt
    if ($LASTEXITCODE) { Stop-Here "The table's window needs PySide6, and it could not be installed. The lines above say why." }
}

# ----- the engine part and the small bot -----

if ($needEngine -or $needBot) {
    $work = Join-Path ([IO.Path]::GetTempPath()) ("pokerscribe-build-" + [IO.Path]::GetRandomFileName())
    Test-Disk 2 $work
    New-Item -ItemType Directory $work | Out-Null
    # What this window has now, to put it back at the end.
    $before = @{}
    foreach ($name in "PATH", "RUSTUP_TOOLCHAIN", "CARGO_TARGET_DIR", "CARGO_PROFILE_RELEASE_LTO", "CARGO_PROFILE_RELEASE_CODEGEN_UNITS",
        "PYO3_PYTHON", "PYO3_USE_RAW_DYLIB") {
        $before[$name] = [Environment]::GetEnvironmentVariable($name)
    }
    try {
        $env:PATH = "$(Split-Path $rustup);$env:PATH"
        if (-not ((& $rustup toolchain list) -match "^$kind")) {
            Write-Host "Getting the kind of Rust that needs no other tools."
            & $rustup toolchain install $kind --profile minimal --no-self-update
            if ($LASTEXITCODE) { Stop-Here "Rust could not be set up. The lines above say why." }
        }
        $env:RUSTUP_TOOLCHAIN = $kind
        $env:CARGO_TARGET_DIR = $work
        # Quicker to build, and the same moves: linking the whole engine as one piece takes minutes and much memory.
        $env:CARGO_PROFILE_RELEASE_LTO = "off"
        $env:CARGO_PROFILE_RELEASE_CODEGEN_UNITS = "16"
        # Python's own library file is used to link with it. The other way needs a tool that this kind of Rust lacks.
        $env:PYO3_PYTHON = $venv
        $env:PYO3_USE_RAW_DYLIB = "0"

        if ($needEngine) {
            Write-Host "Building the engine part. This takes a few minutes; nothing else has to be done."
            & cargo build --release --locked --quiet --manifest-path engine\Cargo.toml -p py --features python
            if ($LASTEXITCODE) { Stop-Here "The engine part could not be built. The lines above say why." }
            $module = ".venv\Lib\site-packages\pokerscribe_engine.pyd"
            Remove-Free $module "The new engine part"
            Copy-Item "$work\release\pokerscribe_engine.dll" $module
            if (-not (Test-Line $venv "import pokerscribe_engine as p; assert p.PLAY_TABLE >= 3")) {
                & $venv -c "import pokerscribe_engine as p; assert p.PLAY_TABLE >= 3"
                Stop-Here "The engine part was built, but Python can't load it. The lines above say why."
            }
        }
        if ($needBot) {
            Write-Host "Building the program that makes the bot (a few minutes)."
            & cargo build --release --locked --quiet --manifest-path engine\Cargo.toml -p play --bin small-bot
            if ($LASTEXITCODE) { Stop-Here "The program that makes the bot could not be built. The lines above say why." }
            # Made beside the old one, which stays until the new one is whole.
            $new = "$place\new"
            if (Test-Path $new) { Remove-Item -Recurse -Force $new }
            New-Item -ItemType Directory -Force $new | Out-Null
            Test-Disk 1 $place
            Write-Host "Making the bot: it plays against itself. You can go on working meanwhile."
            try {  # a PC that falls asleep would stop the work
                Add-Type -Namespace PokerScribe -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);'
                [PokerScribe.Power]::SetThreadExecutionState([uint32]2147483649) | Out-Null
            } catch { }
            $more = @()
            if ($Rounds) { $more = "--rounds", $Rounds }
            & "$work\release\small-bot.exe" $new $more
            if ($LASTEXITCODE) { Stop-Here "The bot could not be made. The lines above say why." }
            Remove-Free "$place\strategy.bps" "The new bot"
            if (Test-Path "$place\tables") { Remove-Item -Recurse -Force "$place\tables" }
            Move-Item "$new\tables" "$place\tables"
            Move-Item "$new\strategy.bps" "$place\strategy.bps"
            Remove-Item -Recurse -Force $new
            Write-Host "Your bot is ready: $place"
        }
    } finally {
        foreach ($name in $before.Keys) { [Environment]::SetEnvironmentVariable($name, $before[$name]) }
        Remove-Item -Recurse -Force $work -ErrorAction SilentlyContinue
    }
}

# ----- the table -----

if ($SetupOnly) {
    Write-Host "Everything is there. Open the table with:  .\play_windows.cmd"
    exit 0
}
$options = @()
if ($Bot) { $options += "--bot", $Bot }
if ($Against) { $options += "--against", $Against }
Write-Host "The table opens. This window closes with it."
& $venv -m app.main --play $options
exit $LASTEXITCODE
