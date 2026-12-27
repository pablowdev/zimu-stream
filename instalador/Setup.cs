// Zimu Stream — Instalador grafico unico para Windows 10/11.
// Compila con el csc.exe incluido en Windows (.NET Framework 4.x, sintaxis C# 5).
// Embebe ZimuStream.payload.zip como recurso y lo instala en %LOCALAPPDATA%\ZimuStream. Lo que queda anotado en Windows (accesos
// directos, desinstalador, arranque con la PC) lo escribe instalado.py, que llama Instalar-Zimu-Stream.ps1 al terminar.

using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("Zimu Stream Installer")]
[assembly: AssemblyProduct("Zimu Stream")]
[assembly: AssemblyDescription("Instalador oficial de Zimu Stream para Windows")]
// La version la pone armar_paquete.py al compilar: sale de server.py
[assembly: AssemblyVersion("0.0.0.0")]
[assembly: AssemblyFileVersion("0.0.0.0")]

namespace ZimuStreamSetup
{
    internal static class NativeMethods
    {
        [DllImport("user32.dll")]
        internal static extern bool SetProcessDPIAware();

        [DllImport("dwmapi.dll")]
        internal static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int attrValue, int attrSize);

        internal delegate bool EnumWindowsProc(IntPtr hwnd, IntPtr lParam);

        [DllImport("user32.dll")]
        internal static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);

        [DllImport("user32.dll")]
        internal static extern bool IsWindowVisible(IntPtr hwnd);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern int GetWindowTextLengthW(IntPtr hwnd);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern int GetWindowTextW(IntPtr hwnd, StringBuilder sb, int maxCount);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern int GetClassNameW(IntPtr hwnd, StringBuilder sb, int maxCount);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern IntPtr FindWindowW(string lpClassName, string lpWindowName);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern uint RegisterWindowMessageW(string lpString);

        [DllImport("user32.dll")]
        internal static extern bool PostMessageW(IntPtr hwnd, uint msg, IntPtr wParam, IntPtr lParam);

        internal static void CloseRunningPanels()
        {
            const uint WM_CLOSE = 0x0010;
            try
            {
                bool foundAny = false;
                // Los segundos son los de antes de la 3.0
                foreach (string[] tray in new[] { new[] { "ZimuStreamTray", "ZimuStream_Quit" }, new[] { "ChinoTVTrayWindowClass", "ChinoTV_Panel_Quit_v1" } })
                {
                    IntPtr trayHwnd = FindWindowW(tray[0], null);
                    uint quitMsg = trayHwnd != IntPtr.Zero ? RegisterWindowMessageW(tray[1]) : 0;
                    if (quitMsg != 0)
                    {
                        PostMessageW(trayHwnd, quitMsg, IntPtr.Zero, IntPtr.Zero);
                        foundAny = true;
                    }
                }
                if (!foundAny)
                {
                    EnumWindows(delegate(IntPtr hwnd, IntPtr lParam)
                    {
                        int len = GetWindowTextLengthW(hwnd);
                        if (len <= 0 || len > 80) return true;
                        StringBuilder title = new StringBuilder(len + 1);
                        GetWindowTextW(hwnd, title, title.Capacity);
                        string t = title.ToString();
                        if (t == "Zimu Stream" || t == "Zimu Subtitler" || t == "Chino TV" || t == "Chino TV — Panel de Control")
                        {
                            StringBuilder cls = new StringBuilder(64);
                            GetClassNameW(hwnd, cls, cls.Capacity);
                            if (cls.ToString() == "TkTopLevel")
                            {
                                PostMessageW(hwnd, WM_CLOSE, IntPtr.Zero, IntPtr.Zero);
                                foundAny = true;
                            }
                        }
                        return true;
                    }, IntPtr.Zero);
                }
                if (foundAny)
                {
                    Thread.Sleep(1100);
                }
            }
            catch
            {
            }
        }

        internal static void TryEnableDarkTitleBar(IntPtr handle)
        {
            try
            {
                int useDark = 1;
                if (DwmSetWindowAttribute(handle, 20, ref useDark, sizeof(int)) != 0)
                {
                    DwmSetWindowAttribute(handle, 19, ref useDark, sizeof(int));
                }
            }
            catch
            {
            }
        }
    }

    internal sealed class DarkButton : Button
    {
        private Color _disabledBackColor = Color.FromArgb(22, 30, 46);
        private Color _disabledForeColor = Color.FromArgb(170, 182, 202);
        private Color _borderColor = Color.Transparent;

        public DarkButton()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer, true);
            FlatStyle = FlatStyle.Flat;
            FlatAppearance.BorderSize = 0;
        }

        public Color DisabledBackColor
        {
            get { return _disabledBackColor; }
            set { _disabledBackColor = value; Invalidate(); }
        }

        public Color DisabledForeColor
        {
            get { return _disabledForeColor; }
            set { _disabledForeColor = value; Invalidate(); }
        }

        public Color CustomBorderColor
        {
            get { return _borderColor; }
            set { _borderColor = value; Invalidate(); }
        }

        private bool _hovering;

        protected override void OnMouseEnter(EventArgs e)
        {
            _hovering = true;
            Invalidate();
            base.OnMouseEnter(e);
        }

        protected override void OnMouseLeave(EventArgs e)
        {
            _hovering = false;
            Invalidate();
            base.OnMouseLeave(e);
        }

        protected override void OnPaint(PaintEventArgs pevent)
        {
            Graphics g = pevent.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(Parent != null ? Parent.BackColor : BackColor);

            Color fill;
            Color textCol;
            if (!Enabled)
            {
                fill = _disabledBackColor;
                textCol = _disabledForeColor;
            }
            else
            {
                fill = _hovering && FlatAppearance.MouseOverBackColor != Color.Empty
                    ? FlatAppearance.MouseOverBackColor
                    : BackColor;
                textCol = ForeColor;
            }

            Rectangle r = new Rectangle(0, 0, Width - 1, Height - 1);
            using (GraphicsPath gp = DarkProgressBar.CreateRoundRect(r, 8))
            using (SolidBrush bg = new SolidBrush(fill))
            {
                g.FillPath(bg, gp);
                if (_borderColor != Color.Transparent)
                {
                    using (Pen pen = new Pen(_borderColor, 1f))
                    {
                        g.DrawPath(pen, gp);
                    }
                }
            }

            TextFormatFlags flags = TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis;
            if (TextAlign == ContentAlignment.MiddleLeft)
            {
                flags = TextFormatFlags.Left | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis;
            }
            TextRenderer.DrawText(g, Text, Font, new Rectangle(6, 0, Width - 12, Height), textCol, flags);
        }
    }

    internal sealed class DarkProgressBar : Control
    {
        private int _value;
        private Color _fillColor = Color.FromArgb(229, 72, 77);
        private bool _animated;
        private float _shimmerPos;

        public DarkProgressBar()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer, true);
            Height = 14;
            BackColor = Color.FromArgb(24, 33, 50);
        }

        public int Value
        {
            get { return _value; }
            set
            {
                int clamped = value < 0 ? 0 : (value > 100 ? 100 : value);
                if (_value != clamped)
                {
                    _value = clamped;
                    Invalidate();
                }
            }
        }

        public Color FillColor
        {
            get { return _fillColor; }
            set
            {
                _fillColor = value;
                Invalidate();
            }
        }

        public bool Animated
        {
            get { return _animated; }
            set
            {
                _animated = value;
                Invalidate();
            }
        }

        public void StepAnimation()
        {
            if (!_animated || _value <= 0 || _value >= 100) return;
            _shimmerPos += 0.032f;
            if (_shimmerPos > 1.35f) _shimmerPos = -0.35f;
            Invalidate();
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            Rectangle rect = new Rectangle(0, 0, Width - 1, Height - 1);
            int rad = Math.Max(4, Height / 2);
            using (GraphicsPath track = CreateRoundRect(rect, rad))
            using (SolidBrush bg = new SolidBrush(Color.FromArgb(24, 33, 50)))
            using (Pen border = new Pen(Color.FromArgb(36, 48, 69), 1f))
            {
                e.Graphics.FillPath(bg, track);
                if (_value > 0)
                {
                    int fillW = Math.Max(Height, (int)Math.Round((Width - 2) * (_value / 100.0)));
                    if (fillW > Width - 2) fillW = Width - 2;
                    Rectangle fillRect = new Rectangle(1, 1, fillW, Height - 3);
                    using (GraphicsPath fillPath = CreateRoundRect(fillRect, Math.Max(3, rad - 1)))
                    using (SolidBrush fillBrush = new SolidBrush(_fillColor))
                    {
                        e.Graphics.FillPath(fillBrush, fillPath);
                        if (_animated && _value < 100 && fillW > 24)
                        {
                            e.Graphics.SetClip(fillPath);
                            int bandW = Math.Max(48, fillW / 3);
                            int cx = (int)(fillRect.X + _shimmerPos * fillW) - bandW / 2;
                            Rectangle shimmerRect = new Rectangle(cx, fillRect.Y, bandW, fillRect.Height);
                            using (LinearGradientBrush lg = new LinearGradientBrush(
                                shimmerRect,
                                Color.FromArgb(0, 255, 255, 255),
                                Color.FromArgb(0, 255, 255, 255),
                                LinearGradientMode.Horizontal))
                            {
                                ColorBlend blend = new ColorBlend();
                                blend.Colors = new Color[] {
                                    Color.FromArgb(0, 255, 255, 255),
                                    Color.FromArgb(75, 255, 255, 255),
                                    Color.FromArgb(0, 255, 255, 255)
                                };
                                blend.Positions = new float[] { 0f, 0.5f, 1f };
                                lg.InterpolationColors = blend;
                                e.Graphics.FillRectangle(lg, shimmerRect);
                            }
                            e.Graphics.ResetClip();
                        }
                    }
                }
                e.Graphics.DrawPath(border, track);
            }
        }

        internal static GraphicsPath CreateRoundRect(Rectangle r, int radius)
        {
            int d = Math.Min(radius * 2, Math.Min(r.Width, r.Height));
            if (d < 2) d = 2;
            GraphicsPath gp = new GraphicsPath();
            gp.AddArc(r.X, r.Y, d, d, 180, 90);
            gp.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            gp.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
            gp.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            gp.CloseFigure();
            return gp;
        }
    }

    internal static class PayloadExtractor
    {
        public const string ResourceName = "ZimuStream.payload.zip";
        public const string AppVersion = "0.0.0";

        private static string LocalFolder(string name)
        {
            string programs = Environment.GetEnvironmentVariable("LOCALAPPDATA");  // la misma que miran los demas programas de Zimu Stream
            return Path.Combine(string.IsNullOrEmpty(programs) ? Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData) : programs, name);
        }

        public static string InstallDir { get { return LocalFolder("ZimuStream"); } }

        // Donde se instalaba antes de la 3.0
        private static string OldInstallDir { get { return LocalFolder("ChinoTV"); } }

        public static bool AlreadyInstalled
        {
            get { return File.Exists(Path.Combine(InstallDir, "server.py")) || File.Exists(Path.Combine(OldInstallDir, "server.py")); }
        }

        // Quien viene de antes de la 3.0 sigue con lo que ya tenia: la carpeta solo cambia de nombre. Si algo la esta usando se instala ahi,
        // y mas tarde cambia sola (actualizador.py).
        public static string TakeInstallDir()
        {
            if (Directory.Exists(InstallDir) || !File.Exists(Path.Combine(OldInstallDir, "server.py"))) return InstallDir;
            for (int i = 0; i < 20; i++)
            {
                try
                {
                    Directory.Move(OldInstallDir, InstallDir);
                    return InstallDir;
                }
                catch (IOException) { }
                catch (UnauthorizedAccessException) { }
                Thread.Sleep(400);
            }
            return OldInstallDir;
        }

        public static int ExtractTo(string targetDir)
        {
            Assembly asm = Assembly.GetExecutingAssembly();
            Stream resStream = asm.GetManifestResourceStream(ResourceName);
            if (resStream == null)
            {
                throw new InvalidOperationException("Embedded payload resource not found: " + ResourceName);
            }

            Directory.CreateDirectory(targetDir);
            string fullTargetRoot = Path.GetFullPath(targetDir).TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar;
            int count = 0;

            using (resStream)
            using (ZipArchive archive = new ZipArchive(resStream, ZipArchiveMode.Read))
            {
                foreach (ZipArchiveEntry entry in archive.Entries)
                {
                    string rawName = entry.FullName.Replace('/', '\\').TrimStart('\\');
                    if (string.IsNullOrEmpty(rawName) || rawName.EndsWith("\\"))
                    {
                        continue;
                    }
                    if (rawName.Equals("LEEME-PRIMERO.txt", StringComparison.OrdinalIgnoreCase) ||
                        rawName.Equals("config.json", StringComparison.OrdinalIgnoreCase))
                    {
                        continue;
                    }

                    string destPath = Path.GetFullPath(Path.Combine(targetDir, rawName));
                    if (!destPath.StartsWith(fullTargetRoot, StringComparison.OrdinalIgnoreCase))
                    {
                        throw new InvalidOperationException("Invalid path in package: " + rawName);
                    }

                    string parentDir = Path.GetDirectoryName(destPath);
                    if (!string.IsNullOrEmpty(parentDir))
                    {
                        Directory.CreateDirectory(parentDir);
                    }

                    using (Stream entryStream = entry.Open())
                    using (FileStream fs = new FileStream(destPath, FileMode.Create, FileAccess.Write, FileShare.None))
                    {
                        entryStream.CopyTo(fs);
                    }
                    count++;
                }
            }
            return count;
        }

    }

    internal sealed class InstallerForm : Form
    {
        private static readonly Color BgColor = Color.FromArgb(11, 15, 23);
        private static readonly Color CardColor = Color.FromArgb(18, 24, 36);
        private static readonly Color Card2Color = Color.FromArgb(24, 33, 50);
        private static readonly Color BorderColor = Color.FromArgb(36, 48, 69);
        private static readonly Color TextColor = Color.FromArgb(243, 246, 252);
        private static readonly Color MutedColor = Color.FromArgb(147, 161, 184);
        private static readonly Color AccentColor = Color.FromArgb(229, 72, 77);
        private static readonly Color AccentHoverColor = Color.FromArgb(240, 85, 90);
        private static readonly Color GreenColor = Color.FromArgb(63, 185, 80);
        private static readonly Color AmberColor = Color.FromArgb(227, 179, 65);

        private static readonly Regex StepRegex = new Regex(@"^\[ZIMU_STEP:(\d+)\]\s*(.+)$", RegexOptions.Compiled);

        private string _installDir;
        private readonly bool _alreadyInstalled;
        private bool _isSpanish;
        private bool _installing;
        private bool _finished;
        private bool _logVisible;
        private int _lastProgress;
        private int _pipCount;
        private int _animTick;
        private string _baseStatusText = "";
        private int _collapsedHeight;
        private int _expandedHeight;

        private System.Windows.Forms.Timer _animTimer;

        private Panel _logoBadge;
        private Label _lblTitle;
        private Label _lblSubtitle;
        private DarkButton _btnLang;

        private Panel _infoCard;
        private Label _lblBullet1;
        private Label _lblBullet2;
        private Label _lblBullet3;
        private Label _lblUpdateHint;

        private Label _lblStatus;
        private Label _lblPercent;
        private DarkProgressBar _progressBar;
        private DarkButton _btnToggleLog;
        private TextBox _txtLog;

        private DarkButton _btnPrimary;
        private DarkButton _btnSecondary;

        public InstallerForm()
        {
            _installDir = PayloadExtractor.InstallDir;
            _alreadyInstalled = PayloadExtractor.AlreadyInstalled;
            _isSpanish = IsSpanishEnvironment();

            SuspendLayout();
            BuildUi();
            AutoScaleDimensions = new SizeF(96f, 96f);
            AutoScaleMode = AutoScaleMode.Dpi;
            ResumeLayout(false);
            PerformLayout();
            _collapsedHeight = ClientSize.Height;
            _expandedHeight = _txtLog.Bottom + Math.Max(16, (int)Math.Round(18.0 * (_collapsedHeight / 420.0)));
            ApplyLanguage();

            _animTimer = new System.Windows.Forms.Timer();
            _animTimer.Interval = 45;
            _animTimer.Tick += OnAnimTick;
        }

        // El logo, con el mismo dibujo que web/logo.svg: esta hecho en un cuadrado de 512
        private static void DrawLogo(Graphics g, float side)
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.ScaleTransform(side / 512f, side / 512f);
            Rectangle all = new Rectangle(0, 0, 512, 512);
            using (GraphicsPath box = new GraphicsPath())
            using (LinearGradientBrush red = new LinearGradientBrush(all, Color.FromArgb(240, 85, 91), Color.FromArgb(219, 49, 76), 90f))
            {
                box.AddArc(0, 0, 228, 228, 180, 90);
                box.AddArc(284, 0, 228, 228, 270, 90);
                box.AddArc(284, 284, 228, 228, 0, 90);
                box.AddArc(0, 284, 228, 228, 90, 90);
                box.CloseFigure();
                g.FillPath(red, box);
            }
            using (GraphicsPath zi = new GraphicsPath(FillMode.Winding))
            {
                zi.AddRectangle(new Rectangle(237, 90, 38, 44));
                zi.AddPolygon(Corners(109, 132, 403, 132, 403, 210, 365, 210, 365, 170, 147, 170, 147, 210, 109, 210));
                zi.AddPolygon(Corners(168, 202, 346, 202, 346, 230, 275, 292, 237, 292, 237, 274, 291, 238, 168, 238));
                zi.AddRectangle(new Rectangle(109, 286, 294, 38));
                zi.StartFigure();
                zi.AddLine(237, 286, 275, 286);
                zi.AddBezier(275, 382, 275, 408, 260, 420, 232, 420);
                zi.AddLine(184, 420, 180, 385);
                zi.AddBezier(228, 385, 235, 385, 237, 382, 237, 375);
                zi.CloseFigure();
                zi.StartFigure();
                zi.AddBezier(326f, 356.5f, 326f, 350.5f, 332.5f, 347f, 337.7f, 350f);
                zi.AddBezier(383.5f, 377.5f, 388.5f, 380.5f, 388.5f, 387.5f, 383.5f, 390.5f);
                zi.AddBezier(337.7f, 418f, 332.5f, 421f, 326f, 417.5f, 326f, 411.5f);
                zi.CloseFigure();
                g.FillPath(Brushes.White, zi);
            }
        }

        private static Point[] Corners(params int[] xy)
        {
            Point[] points = new Point[xy.Length / 2];
            for (int i = 0; i < points.Length; i++) points[i] = new Point(xy[2 * i], xy[2 * i + 1]);
            return points;
        }

        internal static bool IsSpanishEnvironment()
        {
            return CultureInfo.CurrentUICulture.TwoLetterISOLanguageName.Equals("es", StringComparison.OrdinalIgnoreCase) ||
                   CultureInfo.CurrentCulture.TwoLetterISOLanguageName.Equals("es", StringComparison.OrdinalIgnoreCase);
        }

        protected override void OnHandleCreated(EventArgs e)
        {
            base.OnHandleCreated(e);
            NativeMethods.TryEnableDarkTitleBar(Handle);
        }

        private void OnAnimTick(object sender, EventArgs e)
        {
            if (!_installing) return;
            _progressBar.StepAnimation();
            _animTick++;

            // Cada ~0.45s animar los puntos suspensivos para que siempre se note actividad viva
            if (_animTick % 10 == 0 && !string.IsNullOrEmpty(_baseStatusText))
            {
                int dots = (_animTick / 10) % 3 + 1;
                string clean = _baseStatusText.TrimEnd('.');
                _lblStatus.Text = clean + new string('.', dots);
            }

            // Mientras pip instala paquetes pesados (entre 68% y 84%), avanzar suavemente cada ~4.5s
            if (_animTick % 100 == 0 && _lastProgress >= 68 && _lastProgress < 84)
            {
                _lastProgress++;
                _progressBar.Value = _lastProgress;
                _lblPercent.Text = string.Format("{0}%", _lastProgress);
            }
            else if (_animTick % 120 == 0 && _lastProgress >= 86 && _lastProgress < 94)
            {
                _lastProgress++;
                _progressBar.Value = _lastProgress;
                _lblPercent.Text = string.Format("{0}%", _lastProgress);
            }
        }

        private void BuildUi()
        {
            Text = "Zimu Stream";
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            MinimizeBox = true;
            BackColor = BgColor;
            ForeColor = TextColor;
            Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            ClientSize = new Size(560, 420);

            try
            {
                Icon exeIcon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
                if (exeIcon != null) Icon = exeIcon;
            }
            catch { }

            _logoBadge = new Panel();
            _logoBadge.Bounds = new Rectangle(28, 24, 52, 52);
            _logoBadge.BackColor = BgColor;
            _logoBadge.Paint += delegate(object s, PaintEventArgs pe)
            {
                DrawLogo(pe.Graphics, Math.Min(_logoBadge.ClientSize.Width, _logoBadge.ClientSize.Height));
            };
            Controls.Add(_logoBadge);

            _lblTitle = new Label();
            _lblTitle.Bounds = new Rectangle(94, 24, 340, 30);
            _lblTitle.Font = new Font("Segoe UI", 16.5f, FontStyle.Bold);
            _lblTitle.ForeColor = TextColor;
            _lblTitle.Text = "Zimu Stream";
            Controls.Add(_lblTitle);

            _lblSubtitle = new Label();
            _lblSubtitle.Bounds = new Rectangle(96, 56, 360, 22);
            _lblSubtitle.Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            _lblSubtitle.ForeColor = MutedColor;
            Controls.Add(_lblSubtitle);

            _btnLang = new DarkButton();
            _btnLang.Bounds = new Rectangle(470, 28, 62, 28);
            _btnLang.CustomBorderColor = BorderColor;
            _btnLang.FlatAppearance.MouseOverBackColor = Card2Color;
            _btnLang.BackColor = CardColor;
            _btnLang.ForeColor = MutedColor;
            _btnLang.DisabledBackColor = CardColor;
            _btnLang.DisabledForeColor = Color.FromArgb(90, 102, 122);
            _btnLang.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            _btnLang.Cursor = Cursors.Hand;
            _btnLang.Click += delegate
            {
                _isSpanish = !_isSpanish;
                ApplyLanguage();
            };
            Controls.Add(_btnLang);

            _infoCard = new Panel();
            _infoCard.Bounds = new Rectangle(28, 96, 504, 164);
            _infoCard.BackColor = CardColor;
            _infoCard.Paint += delegate(object s, PaintEventArgs pe)
            {
                using (Pen p = new Pen(BorderColor, 1f))
                {
                    pe.Graphics.DrawRectangle(p, 0, 0, _infoCard.Width - 1, _infoCard.Height - 1);
                }
            };
            Controls.Add(_infoCard);

            _lblBullet1 = CreateBulletLabel(16, 16);
            _lblBullet2 = CreateBulletLabel(16, 54);
            _lblBullet3 = CreateBulletLabel(16, 92);
            _infoCard.Controls.Add(_lblBullet1);
            _infoCard.Controls.Add(_lblBullet2);
            _infoCard.Controls.Add(_lblBullet3);

            _lblUpdateHint = new Label();
            _lblUpdateHint.Bounds = new Rectangle(16, 130, 472, 24);
            _lblUpdateHint.Font = new Font("Segoe UI", 8.5f, FontStyle.Italic);
            _lblUpdateHint.ForeColor = GreenColor;
            _infoCard.Controls.Add(_lblUpdateHint);

            _lblStatus = new Label();
            _lblStatus.Bounds = new Rectangle(28, 278, 434, 22);
            _lblStatus.Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            _lblStatus.ForeColor = TextColor;
            Controls.Add(_lblStatus);

            _lblPercent = new Label();
            _lblPercent.Bounds = new Rectangle(466, 278, 66, 22);
            _lblPercent.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            _lblPercent.ForeColor = MutedColor;
            _lblPercent.TextAlign = ContentAlignment.MiddleRight;
            _lblPercent.Text = "";
            Controls.Add(_lblPercent);

            _progressBar = new DarkProgressBar();
            _progressBar.Bounds = new Rectangle(28, 306, 504, 14);
            _progressBar.Visible = false;
            Controls.Add(_progressBar);

            _btnToggleLog = new DarkButton();
            _btnToggleLog.Bounds = new Rectangle(28, 352, 142, 36);
            _btnToggleLog.FlatAppearance.MouseOverBackColor = CardColor;
            _btnToggleLog.BackColor = BgColor;
            _btnToggleLog.ForeColor = MutedColor;
            _btnToggleLog.Font = new Font("Segoe UI", 8.5f, FontStyle.Regular);
            _btnToggleLog.TextAlign = ContentAlignment.MiddleLeft;
            _btnToggleLog.Cursor = Cursors.Hand;
            _btnToggleLog.Visible = false;
            _btnToggleLog.Click += delegate { SetLogVisible(!_logVisible); };
            Controls.Add(_btnToggleLog);

            _btnSecondary = new DarkButton();
            _btnSecondary.Bounds = new Rectangle(216, 350, 112, 42);
            _btnSecondary.CustomBorderColor = BorderColor;
            _btnSecondary.FlatAppearance.MouseOverBackColor = Card2Color;
            _btnSecondary.BackColor = CardColor;
            _btnSecondary.ForeColor = TextColor;
            _btnSecondary.DisabledBackColor = Color.FromArgb(16, 22, 34);
            _btnSecondary.DisabledForeColor = Color.FromArgb(115, 128, 150);
            _btnSecondary.Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            _btnSecondary.Cursor = Cursors.Hand;
            _btnSecondary.Click += delegate
            {
                if (!_installing) Close();
            };
            Controls.Add(_btnSecondary);

            _btnPrimary = new DarkButton();
            _btnPrimary.Bounds = new Rectangle(338, 350, 194, 42);
            _btnPrimary.FlatAppearance.MouseOverBackColor = AccentHoverColor;
            _btnPrimary.BackColor = AccentColor;
            _btnPrimary.ForeColor = Color.White;
            _btnPrimary.DisabledBackColor = Color.FromArgb(128, 46, 52);
            _btnPrimary.DisabledForeColor = Color.FromArgb(245, 225, 226);
            _btnPrimary.Font = new Font("Segoe UI", 10f, FontStyle.Bold);
            _btnPrimary.Cursor = Cursors.Hand;
            _btnPrimary.Click += OnPrimaryClick;
            Controls.Add(_btnPrimary);

            _txtLog = new TextBox();
            _txtLog.Bounds = new Rectangle(28, 412, 504, 146);
            _txtLog.Multiline = true;
            _txtLog.ReadOnly = true;
            _txtLog.ScrollBars = ScrollBars.Vertical;
            _txtLog.BackColor = Color.FromArgb(8, 11, 18);
            _txtLog.ForeColor = Color.FromArgb(182, 198, 224);
            _txtLog.BorderStyle = BorderStyle.FixedSingle;
            _txtLog.Font = new Font("Consolas", 8.5f, FontStyle.Regular);
            _txtLog.Visible = false;
            Controls.Add(_txtLog);

            FormClosing += delegate(object s, FormClosingEventArgs e)
            {
                if (_installing)
                {
                    e.Cancel = true;
                }
            };
        }

        private Label CreateBulletLabel(int x, int y)
        {
            Label lbl = new Label();
            lbl.Bounds = new Rectangle(x, y, 472, 34);
            lbl.Font = new Font("Segoe UI", 9.3f, FontStyle.Regular);
            lbl.ForeColor = TextColor;
            return lbl;
        }

        private void SetLogVisible(bool visible)
        {
            _logVisible = visible;
            _txtLog.Visible = visible;
            ClientSize = new Size(ClientSize.Width, visible ? _expandedHeight : _collapsedHeight);
            UpdateToggleLogText();
        }

        private void UpdateToggleLogText()
        {
            if (_isSpanish)
            {
                _btnToggleLog.Text = _logVisible ? "Ocultar detalle ▲" : "Ver detalle ▾";
            }
            else
            {
                _btnToggleLog.Text = _logVisible ? "Hide details ▲" : "Show details ▾";
            }
        }

        private void ApplyLanguage()
        {
            _btnLang.Text = _isSpanish ? "EN" : "ES";
            if (_isSpanish)
            {
                Text = "Instalador de Zimu Stream";
                _lblSubtitle.Text = "Tus videos, siempre con subtítulos   ·   v" + PayloadExtractor.AppVersion;
                _lblBullet1.Text = "✓  Se instala sola, con un clic.";
                _lblBullet2.Text = "✓  Prepara el reproductor, los subtítulos y la conexión con el celular y la tele.";
                _lblBullet3.Text = "✓  Crea el ícono «Zimu Stream» en tu Escritorio y en el Menú Inicio.";
                _lblUpdateHint.Text = _alreadyInstalled
                    ? "Ya tenés Zimu Stream instalado: se actualizará manteniendo tus videos y ajustes."
                    : "Tus videos y tu configuración quedan siempre en tu propia PC.";

                if (!_installing && !_finished)
                {
                    _lblStatus.Text = "Listo para instalar (la primera vez tarda unos minutos).";
                    _btnPrimary.Text = _alreadyInstalled ? "Actualizar Zimu Stream" : "Instalar Zimu Stream";
                    _btnSecondary.Text = "Cancelar";
                }
                else if (_finished)
                {
                    _lblStatus.Text = "¡Listo! Zimu Stream ya está abierto en tu PC.";
                    _btnPrimary.Text = "Finalizar";
                    _btnSecondary.Visible = false;
                }
            }
            else
            {
                Text = "Zimu Stream Installer";
                _lblSubtitle.Text = "Your videos, always with subtitles   ·   v" + PayloadExtractor.AppVersion;
                _lblBullet1.Text = "✓  Installs itself, with one click.";
                _lblBullet2.Text = "✓  Sets up the player, the subtitles, and the connection to your phone and TV.";
                _lblBullet3.Text = "✓  Adds the «Zimu Stream» icon to your Desktop and Start Menu.";
                _lblUpdateHint.Text = _alreadyInstalled
                    ? "Zimu Stream is already installed: your videos and settings will be preserved."
                    : "Your videos and settings always stay on your own PC.";

                if (!_installing && !_finished)
                {
                    _lblStatus.Text = "Ready to install (first setup takes a few minutes).";
                    _btnPrimary.Text = _alreadyInstalled ? "Update Zimu Stream" : "Install Zimu Stream";
                    _btnSecondary.Text = "Cancel";
                }
                else if (_finished)
                {
                    _lblStatus.Text = "All set! Zimu Stream is now open on your PC.";
                    _btnPrimary.Text = "Finish";
                    _btnSecondary.Visible = false;
                }
            }
            UpdateToggleLogText();
        }

        private void OnPrimaryClick(object sender, EventArgs e)
        {
            if (_finished)
            {
                Close();
                return;
            }
            if (_installing) return;
            StartInstallation();
        }

        private void StartInstallation()
        {
            _installing = true;
            _finished = false;
            _lastProgress = 5;
            _pipCount = 0;
            _animTick = 0;
            _txtLog.Clear();

            _btnPrimary.Enabled = false;
            _btnPrimary.Text = _isSpanish ? "Instalando..." : "Installing...";
            _btnSecondary.Enabled = false;
            _btnLang.Enabled = false;

            _progressBar.Visible = true;
            _progressBar.FillColor = AccentColor;
            _progressBar.Value = 5;
            _progressBar.Animated = true;
            _lblPercent.Text = "5%";
            _lblPercent.ForeColor = TextColor;
            _lblStatus.ForeColor = TextColor;
            _baseStatusText = _isSpanish ? "Preparando archivos de Zimu Stream" : "Extracting Zimu Stream files";
            _lblStatus.Text = _baseStatusText + "...";
            _btnToggleLog.Visible = true;

            _animTimer.Start();

            Thread worker = new Thread(RunInstallationThread);
            worker.IsBackground = true;
            worker.Start();
        }

        private void AppendLog(string line)
        {
            if (string.IsNullOrEmpty(line)) return;
            if (InvokeRequired)
            {
                try { BeginInvoke(new Action<string>(AppendLog), line); } catch { }
                return;
            }
            _txtLog.AppendText(line + Environment.NewLine);
        }

        private void SetStep(int pct, string text)
        {
            if (InvokeRequired)
            {
                try { BeginInvoke(new Action<int, string>(SetStep), pct, text); } catch { }
                return;
            }
            if (pct > _lastProgress) _lastProgress = pct;
            _progressBar.Value = _lastProgress;
            _lblPercent.Text = string.Format("{0}%", _lastProgress);
            if (!string.IsNullOrEmpty(text))
            {
                _baseStatusText = text;
                _lblStatus.Text = text;
            }
        }

        private void HandleFineProgress(string line)
        {
            if (_lastProgress < 66 || _lastProgress >= 95) return;

            if (line.StartsWith("Collecting ", StringComparison.OrdinalIgnoreCase) ||
                line.StartsWith("Downloading ", StringComparison.OrdinalIgnoreCase) ||
                line.StartsWith("Using cached ", StringComparison.OrdinalIgnoreCase))
            {
                _pipCount++;
                int pct = Math.Min(79, 68 + (_pipCount / 2));
                string msg = _isSpanish
                    ? "Descargando componentes de Zimu Stream"
                    : "Downloading Zimu Stream components";
                SetStep(pct, msg);
            }
            else if (line.StartsWith("Building wheel", StringComparison.OrdinalIgnoreCase))
            {
                SetStep(80, _isSpanish ? "Preparando paquetes de idioma" : "Preparing language packages");
            }
            else if (line.StartsWith("Installing collected packages:", StringComparison.OrdinalIgnoreCase))
            {
                SetStep(82, _isSpanish ? "Instalando componentes en tu PC (falta poco)" : "Installing components (almost there)");
            }
            else if (line.StartsWith("Successfully installed", StringComparison.OrdinalIgnoreCase))
            {
                SetStep(85, _isSpanish ? "Componentes instalados" : "Components installed");
            }
            else if (line.IndexOf("Bajando modelo", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                SetStep(89, _isSpanish ? "Descargando traductores locales" : "Downloading offline translators");
            }
            else if (line.IndexOf("Modelo ", StringComparison.OrdinalIgnoreCase) >= 0 &&
                     line.IndexOf("listo", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                SetStep(93, _isSpanish ? "Traductores listos" : "Translators ready");
            }
        }

        private void RunInstallationThread()
        {
            try
            {
                NativeMethods.CloseRunningPanels();
                _installDir = PayloadExtractor.TakeInstallDir();
                AppendLog("[1] Extracting Zimu Stream -> " + _installDir);
                int extracted = PayloadExtractor.ExtractTo(_installDir);
                AppendLog(string.Format("[OK] {0} files installed.", extracted));
                SetStep(16, _isSpanish ? "Verificando componentes" : "Checking components");

                string psScript = Path.Combine(_installDir, "instalador\\Instalar-Zimu-Stream.ps1");
                if (!File.Exists(psScript))
                {
                    throw new FileNotFoundException("No se encontró el script de configuración.", psScript);
                }

                ProcessStartInfo psi = new ProcessStartInfo();
                psi.FileName = "powershell.exe";
                psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -File \"" + psScript + "\" -NoLaunch";
                psi.WorkingDirectory = _installDir;
                psi.UseShellExecute = false;
                psi.CreateNoWindow = true;
                psi.RedirectStandardOutput = true;
                psi.RedirectStandardError = true;
                psi.StandardOutputEncoding = Encoding.UTF8;
                psi.StandardErrorEncoding = Encoding.UTF8;

                using (Process proc = new Process())
                {
                    proc.StartInfo = psi;
                    proc.OutputDataReceived += delegate(object s, DataReceivedEventArgs ev)
                    {
                        if (ev.Data == null) return;
                        string line = ev.Data.Trim();
                        if (line.Length == 0) return;

                        Match m = StepRegex.Match(line);
                        if (m.Success)
                        {
                            int pct;
                            if (int.TryParse(m.Groups[1].Value, out pct))
                            {
                                string msg = m.Groups[2].Value.Trim();
                                SetStep(pct, msg);
                                AppendLog(string.Format("[{0}%] {1}", pct, msg));
                                return;
                            }
                        }
                        HandleFineProgress(line);
                        AppendLog(line);
                    };
                    proc.ErrorDataReceived += delegate(object s, DataReceivedEventArgs ev)
                    {
                        if (!string.IsNullOrEmpty(ev.Data))
                        {
                            AppendLog(ev.Data);
                        }
                    };

                    proc.Start();
                    proc.BeginOutputReadLine();
                    proc.BeginErrorReadLine();
                    proc.WaitForExit();

                    if (proc.ExitCode != 0)
                    {
                        throw new Exception(string.Format(
                            _isSpanish
                                ? "La instalación terminó con un error (código {0}). Revisá el detalle abajo."
                                : "Setup finished with an error (exit code {0}). Check details below.",
                            proc.ExitCode));
                    }
                }

                BeginInvoke(new Action(OnInstallSuccess));
            }
            catch (Exception ex)
            {
                BeginInvoke(new Action<string>(OnInstallError), ex.Message);
            }
        }

        private void OnInstallSuccess()
        {
            _animTimer.Stop();
            _installing = false;
            _finished = true;
            _progressBar.Animated = false;
            _progressBar.FillColor = GreenColor;
            _progressBar.Value = 100;
            _lblPercent.Text = "100%";
            _lblPercent.ForeColor = GreenColor;
            _lblStatus.ForeColor = GreenColor;

            _btnPrimary.Enabled = true;
            _btnPrimary.BackColor = GreenColor;
            _btnPrimary.FlatAppearance.MouseOverBackColor = Color.FromArgb(74, 204, 92);
            _btnSecondary.Enabled = true;
            _btnLang.Enabled = true;

            ApplyLanguage();
            // Al terminar la instalacion, abrir automaticamente el Panel (cerrando cualquier copia previa)
            // y la interfaz de Zimu Stream en el navegador por defecto.
            LaunchApp(true);
        }

        private void OnInstallError(string message)
        {
            _animTimer.Stop();
            _installing = false;
            _finished = false;
            _progressBar.Animated = false;
            _progressBar.FillColor = AmberColor;
            _lblStatus.ForeColor = AmberColor;
            _lblStatus.Text = message;

            _btnPrimary.Enabled = true;
            _btnPrimary.BackColor = AccentColor;
            _btnPrimary.Text = _isSpanish ? "Reintentar" : "Retry";
            _btnSecondary.Enabled = true;
            _btnSecondary.Text = _isSpanish ? "Cerrar" : "Close";
            _btnLang.Enabled = true;

            SetLogVisible(true);
        }

        private void LaunchApp(bool openBrowser)
        {
            try
            {
                NativeMethods.CloseRunningPanels();
                string venvPyw = Path.Combine(_installDir, "venv\\Scripts\\pythonw.exe");
                string panelPy = Path.Combine(_installDir, "panel_control.py");
                string batPath = Path.Combine(_installDir, "Zimu-Stream.bat");
                string extraArgs = openBrowser ? " --replace --open-browser" : " --replace";

                if (File.Exists(venvPyw) && File.Exists(panelPy))
                {
                    ProcessStartInfo psi = new ProcessStartInfo();
                    psi.FileName = venvPyw;
                    psi.Arguments = "\"" + panelPy + "\"" + extraArgs;
                    psi.WorkingDirectory = _installDir;
                    psi.UseShellExecute = false;
                    Process.Start(psi);
                }
                else if (File.Exists(batPath))
                {
                    ProcessStartInfo psi = new ProcessStartInfo();
                    psi.FileName = batPath;
                    psi.WorkingDirectory = _installDir;
                    psi.UseShellExecute = true;
                    Process.Start(psi);
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Zimu Stream", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }
    }

    internal static class Program
    {
        [STAThread]
        private static int Main(string[] args)
        {
            if (args != null && args.Length > 0)
            {
                string cmd = args[0].Trim().ToLowerInvariant();
                if (cmd == "--version" || cmd == "-v")
                {
                    Console.WriteLine("Zimu Stream Setup " + PayloadExtractor.AppVersion);
                    return 0;
                }
                if (cmd == "--extract-only" && args.Length >= 2)
                {
                    try
                    {
                        int n = PayloadExtractor.ExtractTo(args[1]);
                        Console.WriteLine(string.Format("OK: extracted {0} files to {1}", n, args[1]));
                        return 0;
                    }
                    catch (Exception ex)
                    {
                        Console.Error.WriteLine("ERROR: " + ex.Message);
                        return 1;
                    }
                }
            }

            try { NativeMethods.SetProcessDPIAware(); } catch { }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new InstallerForm());
            return 0;
        }
    }
}
