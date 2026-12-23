"""Local, strict MEISTER Matplotlib configuration."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
ROOT = Path(__file__).resolve().parent
def configure(fallback=False):
    plt.style.use(ROOT / "meister.mplstyle")
    if fallback:
        family = "DejaVu Sans"
        print("EXPLICIT figure fallback: DejaVu Sans")
    else:
        fonts = ROOT / "assets" / "fonts"
        family = font_manager.FontProperties(fname=fonts/"Inter-Regular.ttf").get_name()
        font_manager.fontManager.ttflist[:] = [f for f in font_manager.fontManager.ttflist
            if f.name != family]
        for name in ("Inter-Regular.ttf", "Inter-Bold.ttf", "Inter-Italic.ttf", "Inter-BoldItalic.ttf"):
            file = fonts / name
            if not file.is_file():
                raise FileNotFoundError(f"{file}: run setup_fonts.py")
            font_manager.fontManager.addfont(file)
        font_manager.fontManager._findfont_cached.cache_clear()
        for weight in ("normal","bold"):
            resolved = Path(font_manager.findfont(font_manager.FontProperties(family=family,weight=weight), fallback_to_default=False))
            if resolved.parent.resolve() != fonts.resolve():
                raise RuntimeError(f"Unexpected font resolution: {resolved}")
        print(f"Figure font: {family}, local pinned release")
    plt.rcParams["font.family"] = [family]
    return plt
