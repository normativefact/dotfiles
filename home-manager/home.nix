{ lib, config, pkgs, ... }: {
  home.username = "normativefact";
  home.homeDirectory = "/home/normativefact";
  home.stateVersion = "26.05";
  # Both inputs track development; their next-release numbers can differ temporarily.
  home.enableNixpkgsReleaseCheck = false;

nix.gc = {
  automatic = true;
  dates = "weekly";       # Runs a user-level systemd timer
  options = "--delete-older-than 14d";
};

imports = [./apps] ++ lib.optional (builtins.pathExists ./local.nix) ./local.nix;
}
