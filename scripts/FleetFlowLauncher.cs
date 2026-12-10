using System;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyTitle("FleetFlow")]
[assembly: AssemblyProduct("FleetFlow")]
[assembly: AssemblyDescription("Inicializador do FleetFlow")]

internal static class FleetFlowLauncher
{
    [STAThread]
    private static int Main()
    {
        string folder = AppDomain.CurrentDomain.BaseDirectory;
        string python = Path.Combine(folder, ".venv", "Scripts", "pythonw.exe");

        if (!File.Exists(python))
            return ShowError("Execute Instalar.bat antes de abrir o FleetFlow.");

        try
        {
            var options = new ProcessStartInfo
            {
                FileName = python,
                Arguments = "-m scripts.desktop open",
                WorkingDirectory = folder,
                UseShellExecute = false,
                CreateNoWindow = true
            };

            using (Process launcher = Process.Start(options))
            {
                launcher.WaitForExit();
                return launcher.ExitCode;
            }
        }
        catch (Win32Exception error)
        {
            return ShowError("Não foi possível abrir o FleetFlow. " + error.Message);
        }
    }

    private static int ShowError(string message)
    {
        MessageBox.Show(message, "FleetFlow", MessageBoxButtons.OK, MessageBoxIcon.Error);
        return 1;
    }
}
