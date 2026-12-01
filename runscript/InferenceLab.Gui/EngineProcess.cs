using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace InferenceLab;

internal sealed class EngineProcess(Process process, SafeFileHandle job) : IDisposable
{
    internal Process Process { get; } = process;

    internal static EngineProcess Start(EngineLaunch launch, string logPath)
    {
        var job = CreateJobObjectW(0, null);
        if (job.IsInvalid)
        {
            job.Dispose();
            throw LastError("Could not create the engine job");
        }

        try
        {
            var limits = new ExtendedLimits { Basic = new BasicLimits { Flags = 0x2000 } }; // Kill on last handle close
            if (!SetInformationJobObject(job, 9, ref limits, (uint)Marshal.SizeOf<ExtendedLimits>()))
                throw LastError("Could not configure the engine job");

            using var log = new FileStream(logPath, FileMode.Create, FileAccess.Write, FileShare.ReadWrite);
            if (!SetHandleInformation(log.SafeFileHandle, 1, 1))
                throw LastError("Could not redirect engine diagnostics");
            var security = new SecurityAttributes
            {
                Length = Marshal.SizeOf<SecurityAttributes>(),
                InheritHandle = true,
            };
            using var input = CreateFileW(@"\\.\NUL", 0x80000000, 3, ref security, 3, 0, 0);
            if (input.IsInvalid)
                throw LastError("Could not open the engine input");

            var startup = new StartupInfo
            {
                Size = Marshal.SizeOf<StartupInfo>(),
                Flags = 0x101, // Use the supplied stdio handles and hide the new console.
                StandardInput = input.DangerousGetHandle(),
                StandardOutput = log.SafeFileHandle.DangerousGetHandle(),
                StandardError = log.SafeFileHandle.DangerousGetHandle(),
            };
            var command = new StringBuilder(string.Join(" ", new[] { launch.Executable }.Concat(launch.Arguments).Select(Quote)));

            // Assign the suspended process before it can start a native engine or another child.
            if (!CreateProcessW(launch.Executable, command, 0, 0, true, 0x14, 0,
                    launch.WorkingDirectory, ref startup, out var info))
                throw LastError("Could not start the engine");

            Process? managed = null;
            try
            {
                if (!AssignProcessToJobObject(job, info.Process))
                    throw LastError("Could not assign the engine to its job");
                managed = Process.GetProcessById((int)info.ProcessId);
                _ = managed.SafeHandle;
                if (ResumeThread(info.Thread) == uint.MaxValue)
                    throw LastError("Could not resume the engine");
                return new EngineProcess(managed, job);
            }
            catch
            {
                TerminateProcess(info.Process, 1);
                managed?.Dispose();
                throw;
            }
            finally
            {
                CloseHandle(info.Thread);
                CloseHandle(info.Process);
            }
        }
        catch
        {
            job.Dispose();
            throw;
        }
    }

    internal async Task StopAsync(bool secondSignal)
    {
        if (!Process.HasExited && TryInterrupt())
        {
            if (secondSignal && !await WaitForEmptyJobAsync(TimeSpan.FromMilliseconds(900)))
                TryInterrupt();
            if (await WaitForEmptyJobAsync(TimeSpan.FromSeconds(5)))
                return;
        }

        if (!IsEmpty() && !TerminateJobObject(job, 1) && !IsEmpty())
            throw LastError("Could not stop the engine");
        if (!await WaitForEmptyJobAsync(TimeSpan.FromSeconds(8)))
            throw new TimeoutException("Windows did not confirm that the engine unloaded.");
    }

    private bool TryInterrupt()
    {
        if (Process.HasExited || !AttachConsole((uint)Process.Id))
            return false;
        try
        {
            if (!SetConsoleCtrlHandler(0, true))
                return false;
            var sent = GenerateConsoleCtrlEvent(0, 0);
            if (sent)
                Thread.Sleep(150);
            return sent;
        }
        finally
        {
            FreeConsole();
        }
    }

    private bool IsEmpty() =>
        QueryInformationJobObject(job, 1, out var stats, (uint)Marshal.SizeOf<JobAccounting>(), 0)
        && stats.ActiveProcesses == 0;

    // CPU time used so far by every process in the job (100 ns units), and the RAM those processes hold now.
    internal (long CpuTime, long WorkingSet)? TryGetUsage()
    {
        if (job.IsClosed || !QueryInformationJobObject(job, 1, out var stats, (uint)Marshal.SizeOf<JobAccounting>(), 0))
            return null;
        const int MaxIds = 256;
        var size = 8 + MaxIds * IntPtr.Size;
        var buffer = Marshal.AllocHGlobal(size);
        try
        {
            long workingSet = 0;
            if (QueryInformationJobObject(job, 3, buffer, (uint)size, 0))
            {
                var count = Marshal.ReadInt32(buffer, 4);
                for (var i = 0; i < count; i++)
                {
                    var id = (int)Marshal.ReadIntPtr(buffer, 8 + i * IntPtr.Size);
                    try
                    {
                        using var child = Process.GetProcessById(id);
                        workingSet += child.WorkingSet64;
                    }
                    catch (ArgumentException) { } // Exited since the list was taken.
                    catch (InvalidOperationException) { }
                }
            }
            return (stats.TotalUserTime + stats.TotalKernelTime, workingSet);
        }
        finally
        {
            Marshal.FreeHGlobal(buffer);
        }
    }

    private async Task<bool> WaitForEmptyJobAsync(TimeSpan timeout)
    {
        var elapsed = Stopwatch.StartNew();
        while (!IsEmpty())
        {
            if (elapsed.Elapsed >= timeout)
                return false;
            await Task.Delay(100).ConfigureAwait(false);
        }
        return true;
    }

    public void Dispose()
    {
        job.Dispose();
        Process.Dispose();
    }

    private static Win32Exception LastError(string message)
    {
        var error = Marshal.GetLastPInvokeError();
        return new Win32Exception(error, $"{message} (Windows error {error}).");
    }

    private static string Quote(string value)
    {
        if (value.Length > 0 && !value.Any(c => c is ' ' or '\t' or '"'))
            return value;

        var quoted = new StringBuilder().Append('"');
        var backslashes = 0;
        foreach (var character in value)
        {
            if (character == '\\')
            {
                backslashes++;
                continue;
            }
            quoted.Append('\\', character == '"' ? backslashes * 2 + 1 : backslashes);
            quoted.Append(character);
            backslashes = 0;
        }
        return quoted.Append('\\', backslashes * 2).Append('"').ToString();
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct BasicLimits
    {
        public long ProcessTime, JobTime;
        public uint Flags;
        public nuint MinimumWorkingSet, MaximumWorkingSet;
        public uint ActiveProcessLimit;
        public nuint Affinity;
        public uint Priority, Scheduling;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct ExtendedLimits
    {
        public BasicLimits Basic;
        public ulong ReadOperations, WriteOperations, OtherOperations, ReadBytes, WriteBytes, OtherBytes;
        public nuint ProcessMemory, JobMemory, PeakProcessMemory, PeakJobMemory;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct JobAccounting
    {
        public long TotalUserTime, TotalKernelTime, PeriodUserTime, PeriodKernelTime;
        public uint PageFaults, TotalProcesses, ActiveProcesses, TerminatedProcesses;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct SecurityAttributes
    {
        public int Length;
        public nint Descriptor;
        [MarshalAs(UnmanagedType.Bool)] public bool InheritHandle;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct StartupInfo
    {
        public int Size;
        public nint Reserved, Desktop, Title;
        public int X, Y, XSize, YSize, XCount, YCount, FillAttribute;
        public uint Flags;
        public ushort ShowWindow, Reserved2Size;
        public nint Reserved2, StandardInput, StandardOutput, StandardError;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct ProcessInfo
    {
        public nint Process, Thread;
        public uint ProcessId, ThreadId;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, ExactSpelling = true, SetLastError = true)]
    private static extern SafeFileHandle CreateJobObjectW(nint attributes, string? name);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetInformationJobObject(SafeFileHandle job, int level, ref ExtendedLimits info, uint length);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool QueryInformationJobObject(SafeFileHandle job, int level, out JobAccounting info, uint length, nint returnedLength);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool QueryInformationJobObject(SafeFileHandle job, int level, nint info, uint length, nint returnedLength);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool AssignProcessToJobObject(SafeFileHandle job, nint process);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool TerminateJobObject(SafeFileHandle job, uint code);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, ExactSpelling = true, SetLastError = true)]
    private static extern SafeFileHandle CreateFileW(string name, uint access, uint share, ref SecurityAttributes security,
        uint mode, uint flags, nint template);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetHandleInformation(SafeFileHandle handle, uint mask, uint flags);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, ExactSpelling = true, SetLastError = true)]
    private static extern bool CreateProcessW(string application, StringBuilder command, nint processAttributes,
        nint threadAttributes, bool inheritHandles, uint flags, nint environment, string currentDirectory,
        ref StartupInfo startup, out ProcessInfo process);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint ResumeThread(nint thread);

    [DllImport("kernel32.dll")]
    private static extern bool TerminateProcess(nint process, uint code);

    [DllImport("kernel32.dll")]
    private static extern bool CloseHandle(nint handle);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool AttachConsole(uint processId);

    [DllImport("kernel32.dll")]
    private static extern bool FreeConsole();

    [DllImport("kernel32.dll")]
    private static extern bool SetConsoleCtrlHandler(nint handler, bool add);

    [DllImport("kernel32.dll")]
    private static extern bool GenerateConsoleCtrlEvent(uint signal, uint group);
}
