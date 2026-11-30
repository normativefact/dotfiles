{ pkgs, ... }: {
  # Elan selects the Lean toolchain specified by each project's lean-toolchain file.
  home.packages = [
    pkgs.elan
    (pkgs.writeShellScriptBin "lean-new-math" ''
      if [ "$#" -ne 1 ]; then
        echo "Usage: lean-new-math PROJECT_NAME" >&2
        exit 2
      fi
      exec ${pkgs.elan}/bin/lake +v4.24.0 new "$1" math
    '')
  ];
}
