{ pkgs, ... }:

{
  home.packages = with pkgs; [
    espeak-ng  # Speech synthesis for Speech Dispatcher
    tenacity   # Privacy-friendly Audacity fork for waveform recording and cleaning
    qpwgraph   # Visual PipeWire patchbay to route mic/desktop streams into recorders
    pavucontrol
  ];
}
