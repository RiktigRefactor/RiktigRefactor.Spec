# Updating dependencies

Dependabot updates the GitHub Actions, the .NET tools in `.config/dotnet-tools.json` and the .NET SDK in `global.json`.
These are updated by hand:

- Node and markdownlint-cli2: their versions in `.mise.toml`, then run `mise lock`.
