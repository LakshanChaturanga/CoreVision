[Setup]
AppName=CoreVision
AppVersion=1.0
AppPublisher=NeatStudio
VersionInfoVersion=1.0.0.0
DefaultDirName={autopf}\CoreVision
DefaultGroupName=CoreVision
OutputDir=Output
OutputBaseFilename=CoreVision_Setup_v1.0
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\CoreVision.exe
WizardStyle=modern dark
WizardSizePercent=120
WizardImageFile=wizard.bmp
WizardSmallImageFile=small.bmp
DisableWelcomePage=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma2
[Messages]
WelcomeLabel1=COREVISION
WelcomeLabel2=DEEP ANALYZER%nA NeatStudio Product%nCreated by Lakshan Chaturanga
[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"
[Files]
Source: "intro.wav"; Flags: dontcopy
Source: "done.wav"; Flags: dontcopy
Source: "dist\CoreVision\*"; DestDir: "{app}"; Flags: recursesubdirs
[Icons]
Name: "{group}\CoreVision"; Filename: "{app}\CoreVision.exe"
Name: "{autodesktop}\CoreVision"; Filename: "{app}\CoreVision.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\CoreVision.exe"; Description: "Launch CoreVision"; Flags: postinstall nowait skipifsilent shellexec
[Code]
function PlaySound(Name: String; Module: Cardinal; Flags: Cardinal): Boolean;
  external 'PlaySoundW@winmm.dll stdcall';

procedure Play(Name: String);
begin
  if not WizardSilent then
  begin
    ExtractTemporaryFile(Name);
    PlaySound(ExpandConstant('{tmp}\') + Name, 0, $20001);
  end;
end;

procedure InitializeWizard;
begin
  Play('intro.wav');
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then Play('done.wav');
end;
