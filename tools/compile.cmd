@echo off
setlocal
pushd "%~dp0.."
set "FINDER=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%FINDER%" goto missing
for /f "usebackq delims=" %%I in (`"%FINDER%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSROOT=%%I"
if not defined VSROOT goto missing
call "%VSROOT%\VC\Auxiliary\Build\vcvars32.bat" >nul
if errorlevel 1 exit /b 1
if not exist build\obj mkdir build\obj
if not exist build\bin mkdir build\bin
cl /nologo /utf-8 /std:c++17 /MT /O2 /EHsc /LD /Ibuild\include /Fo:build\obj\MoScene.obj src\MoScene.cpp /link /DEF:src\MoScene.def /OUT:build\bin\MoScene.dll /IMPLIB:build\obj\MoScene.lib
if errorlevel 1 exit /b 1
cl /nologo /utf-8 /std:c++17 /MT /O2 /EHsc /Fo:build\obj\Desktop.obj src\Desktop.cpp build\obj\MoScene.lib /link /SUBSYSTEM:WINDOWS /OUT:build\bin\Gallery.exe user32.lib
exit /b %ERRORLEVEL%
:missing
echo Visual Studio C++ x86/x64 build tools and the Windows SDK are required. 1>&2
exit /b 1
