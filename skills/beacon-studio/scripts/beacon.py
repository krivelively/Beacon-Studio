"""Beacon Studio / Java 1.21.1. Local files only. Python >=3.10."""
import argparse
import functools
import gzip
import http.server
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

SKILL = Path(__file__).resolve().parent.parent
STATES = json.loads((SKILL / "assets/states.json").read_text("utf8"))
BUILDERS = {**dict.fromkeys(range(3, 6), "fantasy"),
            **dict.fromkeys(range(50, 56), "six_trades"),
            56: "jiangnan56", 57: "port57", 58: "amber58"}
LIMIT = 64_000_000
MODS = None


def load_mods(path):
    data = json.loads(Path(path).read_text("utf8"))
    catalog = {}
    for block in data.get("blocks", []):
        catalog[block["id"]] = block.get("properties") or {}
    if not catalog:
        raise ValueError("模组目录为空")
    return catalog


def repository(path):
    for folder in ([path] if path else [SKILL.parent.parent, Path.cwd()]):
        if all((folder / n).is_file() for n in ("studio.html", "registry.json", "plans.json")):
            return folder.resolve()
    raise ValueError("需要 Beacon-Studio 网站仓库。在子命令前指定 --repo 目录。")


@functools.lru_cache(100000)
def state(token):
    if MODS is not None:
        mod = re.fullmatch(r"([a-z0-9_.-]+):([a-z0-9_]+)(?:\[([a-zA-Z0-9_=,]+)\])?", token)
        if mod and mod[1] != "minecraft":
            full = f"{mod[1]}:{mod[2]}"
            if full not in MODS:
                raise ValueError(f"未知方块 {token!r}")
            seen = set()
            props = MODS[full]
            for arg in (mod[3] or "").split(",") if mod[3] else []:
                name, _, value = arg.partition("=")
                if name in seen or (props and name in props and value not in props[name]):
                    raise ValueError(f"无效或重复属性 {arg!r} / {full}")
                seen.add(name)
            return full
    match = re.fullmatch(r"(?:minecraft:)?([a-z0-9_]+)(?:\[([a-zA-Z0-9_=,]+)\])?", token)
    if not match or match[1] not in STATES:
        raise ValueError(f"未知方块 {token!r}")
    k = match[1]
    seen = set()
    for arg in (match[2] or "").split(",") if match[2] else []:
        name, _, value = arg.partition("=")
        if name in seen or value not in STATES[k].get(name, []):
            raise ValueError(f"无效或重复属性 {arg!r} / {k}")
        seen.add(name)
    return k


def check(raw, clear=(), connected=False):
    if len(raw) > LIMIT:
        raise ValueError("超过 64 MB")
    occupied, air = set(), set()
    kinds = set()
    lo, hi = [351, 250, 351], [-351, -135, -351]
    for n, line in enumerate(io.BytesIO(raw), 1):
        if n > 950000:
            raise ValueError("超过 950000 行")
        if not line.strip() or line.lstrip().startswith(b"#"):
            continue
        try:
            a, b, c, token = line.decode("utf8").split()
            x, y, z = pos = (int(a), int(b), int(c))
            if abs(x) > 350 or abs(z) > 350 or not -134 <= y <= 249:
                raise ValueError(f"工作台越界 {pos}")
            if pos in occupied or pos in air:
                raise ValueError(f"坐标重复 {pos}")
            kind = state(token)
            if kind in {"air", "cave_air", "void_air"}:
                air.add(pos)
                continue
            kinds.add(kind)
            for x0, y0, z0, x1, y1, z1 in clear:
                if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
                    raise ValueError(f"净空被占用 {pos} {token}")
            occupied.add(pos)
            for i, v in enumerate(pos):
                if v < lo[i]:
                    lo[i] = v
                if v > hi[i]:
                    hi[i] = v
        except ValueError as err:
            raise ValueError(f"第 {n} 行：{err}") from err
    total = len(occupied)
    if not total:
        raise ValueError("蓝图为空")
    if connected:
        stack = [occupied.pop()]
        while stack:
            x, y, z = stack.pop()
            for p in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
                if p in occupied:
                    occupied.remove(p)
                    stack.append(p)
        if occupied:
            raise ValueError(f"存在独立组件，例如 {next(iter(occupied))}")
    if air:
        print(f"保留 {len(air)} 个显式空气记录，未计入占位。")
    print(f"{total:,} 格 / {len(kinds)} 种 / XYZ {lo} .. {hi}")


def export(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)
    print(path)


def extract(folder, titles, number, dest):
    matches = [(k, v) for k, v in titles.items() if int(k.split()[0]) == number]
    if len(matches) != 1:
        raise ValueError("未找到唯一编号，请先运行 list。新样板请用 generate。")
    title, blob = matches[0]
    if not re.fullmatch(r"\d+-[0-9a-f]+\.bin", blob):
        raise ValueError("目录中存在未识别的蓝图文件名")
    file = (folder / "plans" / blob).resolve()
    if file.parent != folder / "plans":
        raise ValueError("蓝图路径越界")
    with file.open("rb") as f:
        compressed = f.read(2) == b"\x1f\x8b"
        f.seek(0)
        raw = (gzip.GzipFile(fileobj=f) if compressed else f).read(LIMIT+1)
    print(title)
    check(raw)
    export(dest, raw)


def generate(number, dest):
    if dest.exists():
        raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(prefix="beacon-") as d:
        script = SKILL / "scripts" / (BUILDERS[number] + ".py")
        subprocess.run([sys.executable, "-B", "-X", "utf8", str(script), str(number)],
                       env={**os.environ, "BEACON_OUT": d, "PYTHONOPTIMIZE": "0"},
                       check=True)
        plan, = (Path(d) / "designs").glob("*.plan")
        survey = list((Path(d) / "survey").glob("*.json"))
        note = dest.with_suffix(".views.json")
        if survey and (note.exists() or note == dest):
            raise FileExistsError(note)
        raw = plan.read_bytes()
        check(raw)
        export(dest, raw)
        if survey:
            export(note, survey[0].read_bytes())


def web(folder, port):
    class Site(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                          ".js": "text/javascript", ".webp": "image/webp"}

        def send_head(self):
            if self.headers.get("Host") not in {f"127.0.0.1:{self.server.server_port}",
                                               f"localhost:{self.server.server_port}"}:
                return self.send_error(403)
            route = unquote(urlsplit(self.path).path)
            if route == "/":
                self.path = "/index.html"
            file = Path(self.translate_path(self.path)).resolve()
            if (not file.is_relative_to(folder) or not file.is_file()
                    or any(p.startswith(".") for p in file.relative_to(folder).parts)
                    or file.suffix.lower() not in {".html", ".css", ".js", ".svg", ".json",
                                                   ".txt", ".webp", ".bin", ".png", ".jpg"}):
                return self.send_error(404)
            return super().send_head()

    handler = functools.partial(Site, directory=str(folder))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"http://127.0.0.1:{server.server_port}/studio.html", flush=True)
        server.serve_forever()


def main():
    global MODS
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, help="Beacon-Studio repository root")
    p.add_argument("--mods", type=Path, help="1.21.1 NeoForge 模组方块目录 JSON")
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("list")
    commands.add_parser("serve").add_argument("--port", type=int, default=18431)
    for name in ("extract", "generate"):
        cmd = commands.add_parser(name)
        cmd.add_argument("id", type=int, choices=sorted(BUILDERS) if name == "generate" else None)
        cmd.add_argument("output", type=Path)
    cmd = commands.add_parser("check")
    cmd.add_argument("file", type=Path)
    cmd.add_argument("--mods", type=Path, help="1.21.1 NeoForge 模组方块目录 JSON")
    cmd.add_argument("--connected", action="store_true")
    cmd.add_argument("--clear", type=int, nargs=6, action="append", default=[],
                     metavar=("X0", "Y0", "Z0", "X1", "Y1", "Z1"))
    a = p.parse_args()
    mods_path = getattr(a, "mods", None)
    if mods_path:
        MODS = load_mods(mods_path)
        state.cache_clear()
    if a.action == "check":
        if any(any(i > j for i, j in zip(b[:3], b[3:])) for b in a.clear):
            raise ValueError("净空最小坐标应在最大坐标之前")
        with a.file.open("rb") as f:
            check(f.read(LIMIT+1), a.clear, a.connected)
    elif a.action == "generate":
        generate(a.id, a.output)
    else:
        folder = repository(a.repo)
        if a.action == "serve":
            web(folder, a.port)
        else:
            titles = json.loads((folder / "plans.json").read_text("utf8"))
            if a.action == "list":
                print(*titles, sep="\n")
            else:
                extract(folder, titles, a.id, a.output)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        sys.exit(f"Beacon: {e}")
