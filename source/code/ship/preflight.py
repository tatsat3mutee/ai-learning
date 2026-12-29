"""Read a deployment file and name what will hurt later."""
import pathlib, re, sys
HERE = pathlib.Path(__file__).parent
# region checks
def find(text, pattern, default=None):
    m = re.search(pattern, text); return m[1] if m else default

def preflight(text):
    say = []; number = lambda p, d: float(find(text, p, d))
    image = find(text, r"image:\s*(\S+)", "")
    if image.endswith(":latest") or ":" not in image.split("/")[-1]: say.append("image has no exact version: you can't tell what runs, or go back")
    if re.search(r"(KEY|TOKEN|PASSWORD|SECRET)\w*,\s*value:", text): say.append("a key is written in the file: everyone with the repository has it")
    grace, need = number(r"terminationGracePeriodSeconds:\s*(\d+)", 30), number(r'LONGEST_ANSWER_SECONDS, value: "(\d+)"', 0) + number(r'LINGER, value: "(\d+)"', 0)
    if grace < need: say.append(f"stops after {grace:.0f} s, but an answer can take {need:.0f} s: people get cut off")
    if "readinessProbe" not in text: say.append("no readiness check: people are sent to copies that aren't ready")
    alive = find(text, r"livenessProbe:[^\n]*\n\s*httpGet: \{path: (\S+),", "")
    if alive not in ("/healthz", "/health"): say.append(f"liveness asks {alive or 'nothing'}: if the provider fails, all copies restart")
    if not re.search(r"limits: \{.*memory", text): say.append("no memory limit: one bad copy can take the whole machine down")
    if number(r"replicas:\s*(\d+)", 1) < 2: say.append("one copy: any restart is an outage")
    return say
# endregion
if __name__ == "__main__":
    for name in ("first_try.yaml", "deployment.yaml"):
        say = preflight((HERE / name).read_text()); print(f"{name}: {len(say) or 'no'} problems")
        for s in say: print("  -", s)
