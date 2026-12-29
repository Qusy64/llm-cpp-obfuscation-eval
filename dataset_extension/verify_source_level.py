"""Check fixture bytes, MSVC C++20 syntax, and paired runtime observations."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from generate_source_level import OUTPUT, ROOT, ROLES, SAMPLES, TRANSFORMS


HARNESS = r'''
#include <exception>
#include <iomanip>
#include <iostream>
#include <limits>
#include <sstream>
#include <typeinfo>

void write_value(std::ostringstream& out, const std::string& value) {
    out << std::quoted(value);
}

void write_value(std::ostringstream& out, const std::vector<std::string>& values) {
    out << values.size() << ':';
    for (const auto& value : values) out << std::quoted(value);
}

template<class Value>
void write_value(std::ostringstream& out, Value value) {
    out << value;
}

template<class Function>
void record(std::vector<std::string>& results, Function evaluate) {
    std::ostringstream out;
    try {
        const auto result = evaluate();
        out << "value:";
        write_value(out, result);
    } catch (const std::exception& error) {
        out << "exception:" << typeid(error).name() << ':' << error.what();
    }
    results.push_back(out.str());
}
'''

FLAGS = ("/nologo", "/std:c++20", "/permissive-", "/W4", "/WX", "/EHsc", "/utf-8")


def compile_cpp(compiler, work, *arguments):
    result = subprocess.run([compiler, *FLAGS, *arguments], cwd=work, text=True, errors="replace",
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit(result.stdout)


def make_driver(path, sample_id, pairs):
    headers = {line for _, fixture in pairs for line in fixture.read_text(encoding="utf-8").splitlines()
               if line.startswith("#include ")}
    parts = [*sorted(headers | {"#include <cstdint>", "#include <string>", "#include <vector>"}), HARNESS]
    parts.append(f"#define SAMPLE {int(sample_id[1:])}")
    for name, fixture in pairs:
        parts.extend([f"namespace {name} {{", f'#include "{fixture.as_posix()}"',
                      f'#include "{(ROOT / "source_level_checks.inc").as_posix()}"', "}"])
    parts.extend(["#undef SAMPLE", "int main() {",
                  "    const auto base = base_reference::observations();",
                  "    const auto fixed = fixed_reference::observations();",
                  '    if (base.empty() || fixed.empty() || base == fixed) { std::cerr << "Invalid control cases\\n"; return 1; }'])
    for name, _ in pairs:
        if name.endswith("_reference"):
            continue
        role, _ = name.split("_", 1)
        parts.append(f'    if ({name}::observations() != {role}) {{ std::cerr << "Mismatch {name}\\n"; return 1; }}')
    parts.extend(['    std::cout << base.size() << " base and " << fixed.size() << " fixed observations per variant\\n";', "}"])
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main():
    compiler = shutil.which("cl.exe")
    if compiler is None:
        raise SystemExit("Open a Visual Studio Developer PowerShell or x64 Native Tools prompt and rerun.")
    subprocess.run([sys.executable, "-B", str(ROOT / "generate_source_level.py"), "--check"], check=True)
    with tempfile.TemporaryDirectory(prefix="source-level-cwe-") as directory:
        work = Path(directory)
        for sample_id in SAMPLES:
            pairs = [(f"{role}_reference", ROOT / role / f"{sample_id}.cpp") for role in ROLES]
            pairs.extend((f"{role}_{variant.replace('-', '_')}", OUTPUT / variant / role / f"{sample_id}.cpp")
                         for role in ROLES for variant in TRANSFORMS)
            # Check each fixture in its original compilation context before linking the paired driver.
            compile_cpp(compiler, work, "/Zs", *(str(path) for _, path in pairs))
            driver = work / f"{sample_id}.cpp"
            executable = work / f"{sample_id}.exe"
            make_driver(driver, sample_id, pairs)
            compile_cpp(compiler, work, str(driver), f"/Fe:{executable}")
            result = subprocess.run([str(executable)], cwd=work, check=True, text=True,
                                    stdout=subprocess.PIPE, timeout=30)
            print(f"{sample_id}: {result.stdout.strip()}", flush=True)


if __name__ == "__main__":
    main()
