using System.Diagnostics;
using System.Globalization;
using System.IO;

namespace InferenceLab;

internal sealed record HardwareSample(DateTime Time, double? VramUsedMib, double? VramTotalMib, double? GpuLoad, double? PowerWatts,
    double? TemperatureC, double? ClockMhz, double? EngineRamMib, double? EngineCpu);

internal sealed record HardwareSnapshot(HardwareSample? Latest, IReadOnlyList<HardwareSample> History, double? PeakVramMib,
    double? PeakRamMib);

// Samples the GPU (one long-running nvidia-smi) and the engine's job (CPU time and RAM of every process in it)
// once a second, keeping two minutes of history. Every reading is also appended to hardware.csv in the run folder.
internal sealed class HardwareMonitor : IDisposable
{
    internal const int HistorySeconds = 120;
    private readonly EngineProcess engine;
    private readonly Process? smi;
    private readonly Timer timer;
    private readonly object gate = new();
    private readonly LinkedList<HardwareSample> history = new();
    private double?[] gpu = new double?[6];
    private long lastCpuTime = -1;
    private long lastCpuStamp;
    private double? peakVram, peakRam;
    private int sampling;
    private StreamWriter? csv;

    internal const string CsvHeader = "time,vram_used_mib,vram_total_mib,gpu_load_pct,power_w,gpu_temp_c,sm_clock_mhz,engine_ram_mib,engine_cpu_pct";

    internal HardwareMonitor(EngineProcess engine, string? csvPath = null)
    {
        this.engine = engine;
        if (csvPath != null)
        {
            try
            {
                var isNew = !File.Exists(csvPath);
                csv = new StreamWriter(new FileStream(csvPath, FileMode.Append, FileAccess.Write, FileShare.ReadWrite | FileShare.Delete));
                if (isNew)
                    csv.WriteLine(CsvHeader);
                csv.Flush();
            }
            catch (IOException)
            {
                csv = null; // History is a convenience: never block a run over it.
            }
        }
        try
        {
            smi = Process.Start(new ProcessStartInfo("nvidia-smi",
                "-i 0 --query-gpu=memory.used,memory.total,utilization.gpu,power.draw,temperature.gpu,clocks.sm " +
                "--format=csv,noheader,nounits -lms 1000")
            {
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true,
            });
            if (smi != null)
            {
                smi.OutputDataReceived += (_, e) => ReadGpu(e.Data);
                smi.ErrorDataReceived += (_, _) => { };
                smi.BeginOutputReadLine();
                smi.BeginErrorReadLine();
            }
        }
        catch (Exception)
        {
            smi = null; // No NVIDIA tools: GPU tiles stay empty.
        }
        timer = new Timer(_ => Sample(), null, 0, 1000);
    }

    internal HardwareSnapshot Snapshot()
    {
        lock (gate)
            return new HardwareSnapshot(history.Last?.Value, history.ToList(), peakVram, peakRam);
    }

    private void ReadGpu(string? line)
    {
        if (string.IsNullOrWhiteSpace(line))
            return;
        var parts = line.Split(',');
        if (parts.Length < 6)
            return;
        var values = parts.Select(p => double.TryParse(p.Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var v) ? v : (double?)null).ToArray();
        lock (gate)
            gpu = values;
    }

    private void Sample()
    {
        if (Interlocked.Exchange(ref sampling, 1) == 1)
            return; // The previous sample is still running.
        try
        {
            SampleCore();
        }
        finally
        {
            Volatile.Write(ref sampling, 0);
        }
    }

    private void SampleCore()
    {
        double? cpu = null, ram = null;
        try
        {
            if (engine.TryGetUsage() is { } usage)
            {
                var stamp = Stopwatch.GetTimestamp();
                if (lastCpuTime >= 0 && stamp > lastCpuStamp)
                {
                    var wall = (stamp - lastCpuStamp) / (double)Stopwatch.Frequency;
                    cpu = Math.Clamp((usage.CpuTime - lastCpuTime) / 1e7 / wall / Environment.ProcessorCount * 100, 0, 100);
                }
                lastCpuTime = usage.CpuTime;
                lastCpuStamp = stamp;
                ram = usage.WorkingSet / 1048576.0;
            }
        }
        catch (Exception) { } // The job closed while stopping.

        lock (gate)
        {
            var sample = new HardwareSample(DateTime.Now, gpu[0], gpu[1], gpu[2], gpu[3], gpu[4], gpu[5], ram, cpu);
            history.AddLast(sample);
            while (history.Count > HistorySeconds)
                history.RemoveFirst();
            if (sample.VramUsedMib is { } vram)
                peakVram = Math.Max(peakVram ?? 0, vram);
            if (ram is { } r)
                peakRam = Math.Max(peakRam ?? 0, r);
            WriteCsv(sample);
        }
    }

    private void WriteCsv(HardwareSample s)
    {
        if (csv == null)
            return;
        static string F(double? v, string format) => v is { } x ? x.ToString(format, CultureInfo.InvariantCulture) : "";
        try
        {
            csv.WriteLine(string.Join(',', s.Time.ToString("yyyy-MM-ddTHH:mm:ss", CultureInfo.InvariantCulture), F(s.VramUsedMib, "0"),
                F(s.VramTotalMib, "0"), F(s.GpuLoad, "0"), F(s.PowerWatts, "0.0"), F(s.TemperatureC, "0"), F(s.ClockMhz, "0"),
                F(s.EngineRamMib, "0"), F(s.EngineCpu, "0.0")));
            csv.Flush();
        }
        catch (IOException) { }
    }

    public void Dispose()
    {
        timer.Dispose();
        lock (gate)
        {
            csv?.Dispose();
            csv = null;
        }
        if (smi != null)
        {
            try
            {
                if (!smi.HasExited)
                    smi.Kill();
            }
            catch (Exception) { }
            smi.Dispose();
        }
    }
}
