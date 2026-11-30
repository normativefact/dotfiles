{ lib, pkgs, ... }:
let
  search = pkgs.writeShellApplication {
    name = "transcript-search";
    runtimeInputs = [ pkgs.python3 pkgs.ripgrep pkgs.fzf pkgs.mpv ];
    text = ''
      exec ${lib.getExe pkgs.python3} ${./search} "$@"
    '';
  };
in {
  home.packages = [ search ];
  xdg.desktopEntries.transcript-search = {
    name = "iCS Transcript Search";
    comment = "Search transcripts and open videos at matching timestamps";
    exec = lib.getExe search;
    icon = "system-search";
    terminal = true;
    categories = [ "Utility" ];
  };
}
