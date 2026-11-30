using System.Threading;
using System.Windows;

namespace InferenceLab;

internal sealed class App : Application
{
    [STAThread]
    private static void Main()
    {
        using var instance = new Mutex(true, @"Local\InferenceLabLauncher", out var first);
        if (!first)
        {
            MessageBox.Show("InferenceLab is already open.", "InferenceLab", MessageBoxButton.OK, MessageBoxImage.Information);
            return;
        }

        new App().Run(new MainWindow());
    }
}