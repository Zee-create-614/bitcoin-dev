#!/usr/bin/env python3
"""Build individual PR revisions and check every selected test on an isolated runner."""
import csv
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

LANES = {
    "psbt": [
        (34, "027564e076c01533f499bcd731ec5e82a12f348c", "feature_p2mr.py rpc_psbt.py p2mr_tests psbt_tests validation_tests"),
    ],
    "policy": [
        (19, "3f524484e29445f46dcbc94adeaa127c3b6ebb83", "p2mr_tests"),
        (29, "f44773b756050d4494e5ab9ac44a51f2f2b8fd98", "p2mr_tests"),
        (22, "f644f97f94925aac7914f09e7991ecfa800aad91", "p2mr_tests"),
        (21, "6b2e23c87efc357af375c78dac70a2ed6aee35a7", "p2mr_tests feature_p2mr.py"),
    ],
    "shrincs": [
        (35, "b5b493b4184d17dfb39f56b905ad96b728df0bd4", "shrincs_tests"),
        (33, "84d26bda728096d6d223a0f41e7b8d594749063e", "shrincs_tests"),
        (31, "ffdd057c200e4fddb7f958bf81e733e025fa9732", "shrincs_tests"),
        (26, "62b12fbff260385ea8d44400a1a1abe0cd9d16e1", "shrincs_tests"),
        (25, "06f1ea3c52070fa60dfe7f14f3a1413e770d8f43", "shrincs_tests"),
    ],
    "signet": [
        (36, "eb2b2b838ebb0834514a83e225ed75ab6be89e26", "feature_signet.py mining_basic.py"),
        (37, "1105441db5d781a4345685bae41b2015d548ebee", "tool_signet_miner.py"),
        (32, "48432e03ea58c9119a73489586709b3e864ef10a", "pow_tests feature_signet.py"),
    ],
    "wallet": [
        (20, "fc07598b0b3d1e4a5b5af59310e44c58cf7bf562", "wallet_importdescriptors.py"),
        (23, "974b783f15595ea217066f2c347acc578e6c583c", "feature_framework_unit_tests.py"),
        (24, "1a165d04a030c7b97b7e1d253278108373347b59", "feature_framework_unit_tests.py"),
        (30, "7b3d8537a7eb6def41def7c84455ce355fdfe1eb", "feature_framework_unit_tests.py"),
    ],
    "activation": [
        (27, "3f733a5d134d906403a44bd7c5b9ff90949d6e89", "feature_p2mr.py"),
        (28, "e20d50cb049b29f66b1feed3c369f3d0bfcccf64", "feature_p2mr.py"),
    ],
}


def run(*args, **kwargs):
    print("+", " ".join(map(str, args)), flush=True)
    return subprocess.run(args, check=True, **kwargs)


def check_csv(path, cases):
    with path.open(newline="") as stream:
        results = list(csv.DictReader(stream))
    for case in cases:
        statuses = [row["status"] for row in results if row["test"] == case]
        if statuses != ["Passed"]:
            raise RuntimeError(f"{case}: {statuses!r}")


def check_xml(path, cases):
    results = ET.parse(path).findall(".//testcase")
    for case in cases:
        hits = [r for r in results if r.get("name") == case]
        if len(hits) != 1 or hits[0].get("status") != "run" or any(
            hits[0].find(tag) is not None for tag in ("skipped", "failure", "error")
        ):
            raise RuntimeError(f"CTest did not report a pass for {case}")


def check_export(src, temp):
    path = "p2mr_script_vectors.json"
    def fields(p):
        data = json.loads(p.read_bytes())
        result = {x["comment"]: [x.get(key) for key in ("error", "standard_error", "witness_error")] for x in data}
        if len(data) != len(result) or not any(v[2] for v in result.values()):
            raise RuntimeError("missing witness controls or duplicate case names")
        return result
    if fields(temp / path) != fields(src / "src/test/data" / path):
        raise RuntimeError("exported error fields differ from reference cases")


def validate(root, src, build, number, sha, wanted):
    print(f"::group::PR {number} at {sha}", flush=True)
    run("git", "-C", src, "checkout", "--detach", sha)
    if subprocess.check_output(["git", "-C", src, "rev-parse", "HEAD"], text=True).strip() != sha:
        raise RuntimeError("checkout mismatch")
    run("git", "-C", src, "diff", "--exit-code", "HEAD")
    run("cmake", "-S", src, "-B", build, "-G", "Ninja",
        "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_CXX_FLAGS_RELEASE=-O1 -g0",
        "-DCMAKE_C_FLAGS_RELEASE=-O2 -g0", "-DENABLE_WALLET=ON", "-DENABLE_IPC=OFF",
        "-DBUILD_GUI=OFF", "-DWITH_ZMQ=OFF", "-DBUILD_TESTS=ON")
    cases = wanted.split()
    units = [x for x in cases if x.endswith("_tests")]
    scripts = [x for x in cases if x.endswith(".py")]
    if sorted(units + scripts) != sorted(cases) or not cases:
        raise RuntimeError("bad test selection")
    temp = root / str(number)
    temp.mkdir()
    env = dict(os.environ, TMPDIR=str(temp), PYTHONDONTWRITEBYTECODE="1")
    for key in list(env):
        if key.startswith("BITCOIN") or key in ("TEST_DUMP_DIR", "PREVIOUS_RELEASES_DIR"):
            del env[key]
    errors = []
    if scripts:
        try:
            run("cmake", "--build", build, "-j", "4", "--target", "bitcoind", "bitcoin-cli",
                "bitcoin-util", "bitcoin", "bitcoin-tx", "bitcoin-wallet")
            node = build / "bin" / "bitcoind"
            env["BITCOIND"] = str(node)
            print("bitcoind SHA256", hashlib.file_digest(node.open("rb"), "sha256").hexdigest(), flush=True)
            if number == 21:
                env["TEST_DUMP_DIR"] = str(temp)
            path = temp / "results.csv"
            run(sys.executable, build / "test/functional/test_runner.py", "-j", "1",
                "--timeout-factor=3", f"--tmpdirprefix={temp}", f"--resultsfile={path}", *scripts, env=env)
            check_csv(path, scripts)
            if number == 21:
                check_export(src, temp)
            print(f"::notice::PR {number} passed {' '.join(scripts)}", flush=True)
        except Exception as exc:
            errors.append(str(exc))
    if units:
        try:
            run("cmake", "--build", build, "-j", "4", "--target", "test_bitcoin")
            xml = temp / "units.xml"
            run("ctest", "--test-dir", build, "-R", "^(" + "|".join(units) + ")$",
                "--output-on-failure", "--no-tests=error", "--output-junit", xml, env=env)
            check_xml(xml, units)
            print(f"::notice::PR {number} passed {' '.join(units)}", flush=True)
        except Exception as exc:
            errors.append(str(exc))
    run("git", "-C", src, "diff", "--exit-code", "HEAD")
    if errors:
        raise RuntimeError(" / ".join(errors))


def main(lane):
    rows = LANES[lane]
    failed = []
    with tempfile.TemporaryDirectory(prefix="shrincs-") as base:
        root = pathlib.Path(base)
        src, build = root / "src", root / "build"
        run("git", "init", "-q", src)
        run("git", "-C", src, "fetch", "--no-tags", "--depth=1",
            "https://github.com/Zee-create-614/bitcoin-dev.git", *(row[1] for row in rows))
        for number, sha, wanted in rows:
            status = "PASS"
            try:
                validate(root, src, build, number, sha, wanted)
            except Exception as exc:
                status = "FAILED"
                failed.append(number)
                print(f"::error::PR {number} {exc}", flush=True)
            finally:
                print("::endgroup::", flush=True)
            result = f"PR {number} {sha[:12]} {status} - {wanted}"
            print(result, flush=True)
            if "GITHUB_STEP_SUMMARY" in os.environ:
                with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
                    print("- " + result, file=f)
    if failed:
        sys.exit(f"Unverified or failing PRs: {failed}")


if __name__ == "__main__":
    main(sys.argv[1])
