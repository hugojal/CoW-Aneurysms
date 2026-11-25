@echo off
rem Genera videos y capturas de ParaView, un modelo cada vez (pvbatch: sin ventana, usa menos memoria).
rem Uso: doble clic, o "lanzar_paraview_videos.bat H1 D2_A" para hacer solo algunos modelos.
cd /d "%~dp0..\.."
set PVB=C:\bin\pvbatch.exe
if not exist "%PVB%" set PVB=C:\Program Files\ParaView 6.2.0\bin\pvbatch.exe
set MODELOS=%*
if "%MODELOS%"=="" set MODELOS=H1 H2 D1_R D1_A D2_R D2_A
if not exist results\paraview_videos_y_capturas mkdir results\paraview_videos_y_capturas
for %%M in (%MODELOS%) do (
  echo ==== %%M %date% %time% >> results\paraview_videos_y_capturas\log_pvbatch.txt
  "%PVB%" --force-offscreen-rendering tools\postproc\paraview_videos_por_modelo.py %%M >> results\paraview_videos_y_capturas\log_pvbatch.txt 2>&1
)
echo FIN %date% %time% >> results\paraview_videos_y_capturas\log_pvbatch.txt
