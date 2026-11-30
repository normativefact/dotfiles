{ config, lib, pkgs, ... }:

let
  settingsPath = "${config.xdg.configHome}/equibop/settings.json";
  defaults = (pkgs.formats.json {}).generate "equibop-settings.json" {
    discordBranch = "stable";
    arRPC = true;
    tray = true;
    minimizeToTray = true;
    checkUpdates = false;
  };
in
{
  home.packages = [
    pkgs.equibop
  ];

  # Equibop rewrites this file when preferences change.
  home.activation.seedEquibopSettings = lib.hm.dag.entryAfter [ "linkGeneration" ] ''
    if [[ ! -e ${lib.escapeShellArg settingsPath} && ! -L ${lib.escapeShellArg settingsPath} ]]; then
      run ${pkgs.coreutils}/bin/install -D -m 0600 ${defaults} ${lib.escapeShellArg settingsPath}
    fi
  '';
}
