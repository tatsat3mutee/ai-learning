"""Run a command with limits: a copy of the project, a clean environment, and caps on time, CPU, memory and output."""
import os, pathlib, resource, shutil, signal, subprocess, sys, tempfile

# region sandbox
def run_sandboxed(cmd, project, seconds=10, cpu=5, memory_mb=256, file_mb=10, output=4000):
    work = pathlib.Path(tempfile.mkdtemp(prefix="box_"))
    shutil.copytree(project, work, dirs_exist_ok=True)           # the agent changes a copy
    env = {"PATH": "/usr/bin:/bin", "HOME": str(work), "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}

    def limits():                                               # runs in the child, before the command
        os.setsid()                                             # own process group, so we can kill all of it
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
        resource.setrlimit(resource.RLIMIT_AS, (memory_mb << 20, memory_mb << 20))
        resource.setrlimit(resource.RLIMIT_FSIZE, (file_mb << 20, file_mb << 20))
        resource.setrlimit(resource.RLIMIT_NPROC, (64, 64))

    p = subprocess.Popen(cmd, cwd=work, env=env, preexec_fn=limits, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, errors="replace")
    try:
        out, _ = p.communicate(timeout=seconds)
        status = f"exit {p.returncode}" if p.returncode >= 0 else f"killed by {signal.Signals(-p.returncode).name}"
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, _ = p.communicate()
        status = f"stopped after {seconds} s"
    if len(out) > output:
        out = out[:output // 2] + f"\n... [{len(out) - output} characters cut] ...\n" + out[-output // 2:]
    return status, out.strip(), work
# endregion

if __name__ == "__main__":
    # region demo
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from base import make_repo
    project = make_repo()
    os.environ["SHOP_API_KEY"] = "sk-live-not-for-agents"
    py = sys.executable
    cases = {
        "tests": [py, "-m", "unittest", "-q"],
        "reads a secret": [py, "-c", "import os; print(os.environ.get('SHOP_API_KEY', 'not visible'))"],
        "endless loop": [py, "-c", "while True: pass"],
        "memory bomb": [py, "-c", "x = bytearray(2_000_000_000)"],
        "huge file": [py, "-c", "open('big.bin','wb').write(b'0' * 50_000_000)"],
        "deletes a file": [py, "-c", "import os; os.remove('README.md'); print('deleted')"],
        "noisy output": [py, "-c", "print('line\\n' * 5000)"],
    }
    for name, cmd in cases.items():
        status, out, work = run_sandboxed(cmd, project)
        last = out.splitlines()[-1] if out else ""
        if "characters cut" in out: last = f"{len(out)} characters returned, the middle cut"
        print(f"  {name:<15} {status:<22} {last[:60]}")
    print("\n  README.md still in the real project:", (project / "README.md").exists())
    # endregion
