{ lib, ... }:

let
  # Pure declarative Nix data
  autostartList = [
    { cmd = "swaybg -i ${../walls/mountain-dark.jpg}"; }
    { cmd = "bash -c waybar"; }
    { cmd = "dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP HYPRLAND_INSTANCE_SIGNATURE"; }
    { cmd = "zen-beta"; workspace = 2; }
    { cmd = "sioyek --new-instance --execute-command open_last_document"; workspace = 1; }
    { cmd = "kitty -e nvim ~/notes/"; workspace = 1; }
    # { cmd = "kitty -e zzola"; workspace = 1; }
    { cmd = "emacsclient -c"; workspace = "special:scratchpad"; }
    { cmd = "wl-paste --type text --watch cliphist -max-items 300 store"; }
    { cmd = "wl-paste --type image --watch cliphist -max-items 300 store"; }
    { cmd = "chromium --app=https://ticktick.com --ozone-platform=wayland"; workspace = "special:scratchpad"; }
  ];

  # Nix compiler: translates Nix attrsets -> Lua hl.exec_cmd calls
  compileExec = app:
    let
      cmdStr = builtins.toJSON app.cmd;
      opts = lib.optionalString (app ? workspace) 
        ", { workspace = ${builtins.toJSON app.workspace} }";
    in
    "    hl.exec_cmd(${cmdStr}${opts})";
in
{
  wayland.windowManager.hyprland.extraConfig = ''
    hl.on("hyprland.start", function()
    ${lib.concatMapStringsSep "\n" compileExec autostartList}
    end)
  '';
}
