"""Check local files, run a dedicated offline Fit 3 server or opt into it."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from brain import fit3
from brain.openzero_config import save_env_values

ROOT = Path(__file__).resolve().parent


def verify_model(path):
    if not path.is_file() or path.stat().st_size != fit3.SIZE:
        raise ValueError(f"Expected {fit3.SIZE:,} bytes for {fit3.FILENAME}. No files were downloaded.")
    digest = hashlib.sha256()
    with path.open("rb") as source:
        if source.read(4) != b"GGUF":
            raise ValueError("Missing GGUF header.")
        source.seek(0)
        for block in iter(lambda: source.read(4 * 1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != fit3.SHA256:
        raise ValueError("Wrong Fit 3 checksum. Choose the pinned GGUF.")


def engine_plan(cpu, requested=0, cores=None):
    if not 0 <= requested <= 2**31 - 1:
        raise ValueError("Choose a thread count from 1 to 2147483647, or 0 for automatic.")
    if cores is None:
        cores = getattr(os, "process_cpu_count", os.cpu_count)() or 1
        if hasattr(os, "sched_getaffinity"):
            try:
                cores = min(cores, len(os.sched_getaffinity(0)))
            except OSError:
                pass
    workers = fit3.zmath_call("threads", max(1, cores), 0, requested)
    return {"threads": workers if cpu or requested else None,
            "batch": fit3.zmath_call("prefill_batch", int(cpu), workers),
            "micro": fit3.zmath_call("micro_batch", int(cpu), workers)}


def serve_args(server, model, port, cpu, threads=0):
    plan = engine_plan(cpu, threads)
    args = [str(server), "-m", str(model), "--alias", fit3.MODEL, "--host", "127.0.0.1",
            "--port", str(fit3.port(port)), "--offline", "--no-webui", "--no-slots", "--jinja",
            "--parallel", "1", "--ctx-size", str(fit3.CONTEXT), "--no-warmup",
            "-b", str(plan["batch"]), "-ub", str(plan["micro"])]
    if plan["threads"] is not None:
        args.extend(("--threads", str(plan["threads"]), "--threads-batch", str(plan["threads"])))
    return args + (["--device", "none", "-ngl", "0"] if cpu else ["--fit", "on", "--fit-target", "1024"])


def zmath_score(executable=None):
    if executable is None:
        score = fit3.zmath_call("main")
        if score != -23:
            raise ValueError("The bundled signed ZMath calculation failed.")
        print(f"Mixed signed score {score}\nSigned V14 products verified 1024")
        return score
    compiler = str(executable.resolve(strict=True))
    with tempfile.TemporaryDirectory(prefix="openzero-zmath-") as directory:
        sample = "zchip_check.zm"
        shutil.copyfile(ROOT / "examples" / sample, Path(directory) / sample)
        for command in (["pkg", "add", "std:zchip_signed"], ["pkg", "verify"]):
            subprocess.run([compiler, *command], cwd=directory, check=True, timeout=60)
        result = subprocess.check_output([compiler, "run", sample], cwd=directory, text=True, timeout=60)
        match = re.fullmatch(r"Mixed signed score (-?\d+)\s+Signed V14 products verified 1024", result.strip())
        if not match or int(match[1]) != -23:
            raise ValueError("Unexpected signed ZMath result. Check the compiler and bundled package.")
        print(result.strip())
        return int(match[1])


def probe(config, executable):
    expected = zmath_score(executable)
    messages = [{"role": "user", "content": "What is the dot product of [3, -4] and [-5, 2]? "
                                            "Return only the signed decimal integer."}]
    answer = fit3.complete(config, messages, max_tokens=512, temperature=0.0)
    if answer != str(expected):
        raise ValueError("The server answered but did not return the exact signed ZMath result. Settings are unchanged.")
    print("Fit 3 matched the local ZMath example. Settings are unchanged.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", type=Path, metavar="GGUF", help="read and verify the local model once")
    action.add_argument("--serve", type=Path, metavar="GGUF", help="verify and launch your own offline server")
    action.add_argument("--status", action="store_true", help="check the server alias without sending a prompt")
    action.add_argument("--activate", action="store_true", help="save this model as the active local node default")
    action.add_argument("--check-v14", nargs="?", default=False, type=Path, metavar="ZMATH",
                        help="verify the bundled signed V14 kernel or check with an external ZMath compiler")
    action.add_argument("--probe", nargs="?", default=False, type=Path, metavar="ZMATH",
                        help="send one synthetic arithmetic request, optionally using an external reference compiler")
    parser.add_argument("--server", type=Path, help="trusted path to llama-server b12969")
    parser.add_argument("--port", type=fit3.port, default=fit3.PORT)
    action.add_argument("--plan", action="store_true", help="show offline launch settings without reading weights")
    parser.add_argument("--threads", type=int, default=0, help="CPU worker limit for --plan or --serve, 0 for automatic")
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args(argv)
    config = {"OPENZERO_FIT3_PORT": str(args.port)}
    try:
        if args.threads and not (args.plan or args.serve):
            parser.error("--threads requires --plan or --serve")
        if args.plan or args.serve:
            plan = engine_plan(args.cpu, args.threads)
            if args.plan:
                print(f"Threads {plan['threads'] or 'engine default'} | prompt batch {plan['batch']} "
                      f"| microbatch {plan['micro']} | context {fit3.CONTEXT}")
                return 0
        if args.check_v14 is not False:
            zmath_score(args.check_v14)
        elif args.probe is not False:
            probe(config, args.probe)
        elif args.check or args.serve:
            if args.serve and (not args.server or not args.server.is_file()):
                parser.error("--serve requires --server PATH to your trusted llama-server")
            model = (args.check or args.serve).resolve()
            print("Checking the complete local GGUF. This reads 30.13 GB.", flush=True)
            verify_model(model)
            print("Verified the pinned Fit 3 GGUF.", flush=True)
            if args.serve:
                server = args.server.resolve()
                env = {k:v for k,v in os.environ.items() if k.upper() in
                       {"PATH", "HOME", "TEMP", "TMP", "TMPDIR", "SYSTEMROOT", "WINDIR", "LD_LIBRARY_PATH"}}
                check = subprocess.run([str(server), "--version"], capture_output=True, text=True, timeout=20,
                                       env=env, check=True)
                if not re.search(r"\b(?:version:\s*|b)12969\b", check.stdout + check.stderr, re.I):
                    parser.error("Use the tested llama.cpp b12969 build.")
                return subprocess.call(serve_args(server, model, args.port, args.cpu, args.threads), env=env)
        else:
            state = fit3.status(config)
            if not state["ready"]:
                parser.error(state["message"])
            print(state["message"])
            if args.activate:
                save_env_values(str(ROOT), {**config, "ACTIVE_MODEL": fit3.MODEL, "LOCAL_ENGINE": "llama.cpp",
                                            "NODE_RECOMMENDED_MODEL": fit3.MODEL, "COMP_MODE": "local"})
                print("Saved the large local model. Restart the OpenZero node to apply it.")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
