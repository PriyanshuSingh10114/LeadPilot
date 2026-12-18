# Start only the isolated Windows demo cluster in this checkout.
$ErrorActionPreference="Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$bin="./scripts/node_modules/@embedded-postgres/windows-x64/native/bin"
if (!(Test-Path "$bin/pg_ctl.exe")) { npm.cmd ci --prefix scripts }
if (!(Test-Path .pgdata/PG_VERSION)) { throw 'Use the documented Compose setup for a fresh checkout.' }
& "$bin/pg_ctl.exe" -D .pgdata -l pg.log -o "-p 55439 -h 127.0.0.1" start
