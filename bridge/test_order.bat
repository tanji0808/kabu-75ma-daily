@echo off
chcp 65001 > nul
rem 2026-12-15: ダブルクリックで、検証用（本物のお金は動かない）のテストの注文を出して、すぐ取り消す
rem kabuステーションを起動してログインしてから使う
cd /d C:\kabu
echo.
echo ==== 1. ブリッジを最新にします ====
powershell -NoProfile -Command "Invoke-WebRequest https://raw.githubusercontent.com/tanji0808/kabu-75ma-daily/main/bridge/kabus_bridge.py -OutFile C:\kabu\kabus_bridge.py"
if errorlevel 1 echo ！最新にできませんでした。今のファイルのまま続けます
echo.
echo ==== 2. 検証用でテストの注文を出します（約定しない値段・すぐ取り消し） ====
python kabus_bridge.py --job test --mode verify
echo.
echo ==== 3. 結果（bridge_log.txt の最後） ====
powershell -NoProfile -Command "Get-Content C:\kabu\bridge_log.txt -Encoding UTF8 -Tail 8"
echo.
echo この画面のスクショを送ってください。何かキーを押すと閉じます。
pause > nul
