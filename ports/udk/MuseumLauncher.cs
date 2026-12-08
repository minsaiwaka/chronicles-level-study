using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
class MuseumLauncher {
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr window);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr window);
    [DllImport("user32.dll")] static extern bool ShowWindowAsync(IntPtr window,int command);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern bool AllowSetForegroundWindow(int processId);
    static void ActivateOnOpen(Process game, IntPtr startingWindow) {
        AllowSetForegroundWindow(game.Id);
        var timer=Stopwatch.StartNew();
        while(timer.ElapsedMilliseconds<20000 && !game.WaitForExit(100)){
            game.Refresh();
            IntPtr window=game.MainWindowHandle;
            if(window==IntPtr.Zero || game.MainWindowTitle!="Chronicles Level Design Study")continue;
            IntPtr foreground=GetForegroundWindow();
            if(foreground==startingWindow || foreground==IntPtr.Zero)SetForegroundWindow(window);
            return;
        }
    }
    static bool FocusMuseum(string executable) {
        foreach (Process p in Process.GetProcessesByName("UDK")) using (p) {
            try {
                if (!string.Equals(p.MainModule.FileName,executable,StringComparison.OrdinalIgnoreCase)) continue;
                IntPtr window=p.MainWindowHandle;
                if (window!=IntPtr.Zero) {
                    if (IsIconic(window)) ShowWindowAsync(window,9);
                    SetForegroundWindow(window);
                    return true;
                }
                if ((DateTime.Now-p.StartTime).TotalSeconds<8) return true;
            } catch (System.ComponentModel.Win32Exception) {} catch (InvalidOperationException) {}
        }
        return false;
    }
    static bool EngineHasShutDown(string log) {
        try {
            using(var input=new FileStream(log,FileMode.Open,FileAccess.Read,FileShare.ReadWrite|FileShare.Delete)) {
                input.Position=Math.Max(0,input.Length-4096);
                byte[] bytes=new byte[input.Length-input.Position];int count=input.Read(bytes,0,bytes.Length);
                string tail=System.Text.Encoding.ASCII.GetString(bytes,0,count).Replace("\0","");
                return tail.Contains("Game engine shut down") && (tail.Contains("Windows client shut down") || tail.Contains("All Windows Closed"));
            }
        } catch(IOException) {return false;}
    }
    [STAThread]
    static int Main(string[] args) {
        string folder = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, @"Runtime\Binaries\Win32");
        string executable=Path.Combine(folder,"UDK.exe");
        bool soak=Array.IndexOf(args,"--soak")>=0;
        bool preview=Array.IndexOf(args,"--ui-preview")>=0;
        bool moveCheck=Array.IndexOf(args,"--verify-movement")>=0;
        bool verify = preview || soak || Array.IndexOf(args, "--verify") >= 0;
        if(!verify && !moveCheck && FocusMuseum(executable)) return 0;
        string logName=(moveCheck?"MuseumMove-":verify?"MuseumVerify-":"MuseumPlay-")+Process.GetCurrentProcess().Id+".log";
        string log=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,@"Runtime\UDKGame\Logs",logName);
        string options = "InkMuseum?game=HuiMo.MoGame" + (verify ? "?MoTest=1" : "") + (soak ? "?MoLong=1" : "") + (preview ? "?MoSpin=1" : "") + (moveCheck ? "?MoMove=1" : "") + " -windowed -ResX=1920 -ResY=1080 -nomovie -nosplash -FORCELOGFLUSH -log=" + logName;
        try {
            var launch=new ProcessStartInfo(Path.Combine(folder, "UDK.exe"), options) { WorkingDirectory = folder, UseShellExecute = false };
            launch.EnvironmentVariables["__COMPAT_LAYER"]="HighDpiAware";
            IntPtr startingWindow=GetForegroundWindow();
            using (Process game = Process.Start(launch)) {
                ActivateOnOpen(game,startingWindow);
                // Some UDK installations keep a worker alive after the engine and window exit.
                while (!game.WaitForExit(1500)) {
                    game.Refresh();
                    if(game.MainWindowHandle!=IntPtr.Zero || !EngineHasShutDown(log)) continue;
                    if(!game.WaitForExit(4500)) {game.Kill();game.WaitForExit();return 0;}
                }
                return game.ExitCode;
            }
        } catch (Exception e) {
            MessageBox.Show("无法启动展厅。请把启动器与 Runtime 文件夹放在一起。\n" + e.Message, "Chronicles Level Design Study");
            return 1;
        }
    }
}
