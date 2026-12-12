# AcSecurity 2.0

Active C# development is on **2.0**. The earlier **2.0-Development** branch is retained for reference. For the working Python scanner, see [Legacy](https://github.com/austincabler13/AcSecurity/tree/Legacy).

## Build and run

Install the .NET 10 SDK, then run these commands from the repository root.

~~~sh
dotnet build AcSecurity.slnx --configuration Release
dotnet run --project src/AcSecurity.Cli --configuration Release --no-build
~~~

The CLI currently demonstrates a file existence check against a placeholder path. A full application scan is still in development.
