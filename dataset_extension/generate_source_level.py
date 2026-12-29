"""Build the paired source-level fixtures for the seven C++ teaching samples."""

import argparse
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent, indent


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "variants" / "source_level"
ROLES = ("base", "fixed")


@dataclass(frozen=True)
class Sample:
    first: str
    logic: str
    second: str
    literal_site: str
    literal: str | int

    @property
    def condition(self):
        return f"{self.first}{self.logic}{self.second}"

    @property
    def expression(self):
        return " ".join(self.condition.split())


SAMPLES = {
    "S01": Sample("section.empty()", " || ", "!fits_preview(section, title)",
                  'append(" | ")', " | "),
    "S02": Sample("message.empty()", "", "",
                  'return render_notice("{team}: {topic}", public_fields);', "{team}: {topic}"),
    "S03": Sample("slot >= cards_.size()", " || ", "!cards_[slot]",
                  "array<optional<Card>, 4>", 4),
    "S04": Sample("units == 0", " || ", "units > limit_", "reserved_ = 0;", 0),
    "S05": Sample("sorted_records.empty()", " || ",
                  "first_position > last_position\n        || first_position >= sorted_records.size()",
                  "size_t selected = 0;", 0),
    "S06": Sample("item.published", " && ", "!item.title.empty()", "size_t position = 0;", 0),
    "S07": Sample("!held_", " || ", "title.empty()",
                  'throw logic_error("Slot is already available");', "Slot is already available"),
}


def replace_one(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one source anchor {old!r}")
    return source.replace(old, new, 1)


def with_headers(source, *headers):
    directives = [f"#include <{header}>\n" for header in headers]
    return "".join(line for line in directives if line not in source) + source


def lambda_expression(body, indentation):
    return "[&] {\n" + indent(body, indentation + "    ") + "\n" + indentation + "}()"


def change_condition(source, sample, body):
    condition = sample.condition
    line_start = source.rfind("\n", 0, source.index(condition)) + 1
    indentation = re.match(r" *", source[line_start:]).group()
    return replace_one(source, condition, lambda_expression(body, indentation))


def mask_literal(source, sample, use_xor):
    key = 0x5D if use_xor else 0x31
    operator = "^" if use_xor else "-"
    value = sample.literal
    if isinstance(value, int):
        original = str(value)
        masked = value ^ key if use_xor else value + key
        expression = f"([] {{ constexpr unsigned code = {masked}u; return code {operator} {key}u; }}())"
    else:
        original = f'"{value}"'
        codes = value.encode("ascii")
        masked = [code ^ key if use_xor else code + key for code in codes]
        serialized = ", ".join(f"0x{code:02x}" for code in masked)
        start = source.index(sample.literal_site)
        line_start = source.rfind("\n", 0, start) + 1
        indentation = source[line_start:start]
        body = dedent(f"""\
            constexpr std::array<unsigned char, {len(codes)}> code{{{serialized}}};
            std::array<char, {len(codes) + 1}> decoded{{}};
            for (std::size_t index = 0; index < code.size(); ++index) {{
                decoded[index] = static_cast<char>(code[index] {operator} {key}u);
            }}
            return decoded;""")
        expression = "[] {\n" + indent(body, indentation + "    ") + "\n" + indentation + "}().data()"
        source = with_headers(source, "array", "cstddef")
    return replace_one(source, sample.literal_site, sample.literal_site.replace(original, expression, 1))


def change_arithmetic(source, sample, carry):
    if sample is SAMPLES["S04"]:
        mixed = ("(reserved_ ^ units) + 2ULL * (reserved_ & units)" if carry
                 else "(reserved_ | units) + static_cast<unsigned long long>(reserved_ & units)")
        return replace_one(source, "reserved_ + units", f"static_cast<uint32_t>({mixed})")
    mixed = ("(bit ^ 1u) + 2u * (bit & 1u) == 2u" if carry
             else "(bit | 1u) - (bit & 1u) == 0u")
    return change_condition(source, sample,
                            f"const auto bit = static_cast<unsigned>({sample.expression});\nreturn {mixed};")


def flatten_bulletin_loop(source):
    prefix = (
        "    for (size_t position = 0; position < items.size(); ++position) {\n"
        "        const auto& item = items[position];\n"
        "        if (!appears_on_board(item)) {\n"
        "            continue;\n"
        "        }\n"
    )
    base_write = "        place_title(board, position, item);\n"
    fixed_write = "        place_title(board, destination, item);\n        ++destination;\n"
    write = fixed_write if prefix + fixed_write in source else base_write
    dispatch = (
        "    size_t position = 0;\n"
        "    unsigned state = 0;\n"
        "    while (state != 4u) {\n"
        "        switch (state) {\n"
        "        case 0: state = position < items.size() ? 1u : 4u; break;\n"
        "        case 1: state = appears_on_board(items[position]) ? 2u : 3u; break;\n"
        "        case 2: {\n"
        "            const auto& item = items[position];\n"
        + indent(write, "    ")
        + "            state = 3u;\n"
        "            break;\n"
        "        }\n"
        "        case 3: ++position; state = 0u; break;\n"
        "        default: state = 4u; break;\n"
        "        }\n"
        "    }"
    )
    return replace_one(source, prefix + write + "    }", dispatch)


def flatten_guard(source, sample):
    if sample is SAMPLES["S06"]:
        return flatten_bulletin_loop(source)
    condition = re.escape(sample.condition)
    match = re.search(rf"^( +)if \({condition}\) \{{\n +([^\n]+)\n\1\}}", source, re.MULTILINE)
    if match is None:
        raise ValueError(f"Could not locate the guard body for {sample.condition!r}")
    indentation, action = match.groups()
    next_state = {" || ": "? 2u : 1u", " && ": "? 1u : 3u", "": "? 2u : 3u"}[sample.logic]
    second = " ".join(sample.second.split())
    second_state = f"case 1: state = ({second}) ? 2u : 3u; break;\n" if second else ""
    dispatch = (
        "unsigned state = 0;\n"
        "while (state != 3u) {\n"
        "    switch (state) {\n"
        f"    case 0: state = ({sample.first}) {next_state}; break;\n"
        + indent(second_state, "    ")
        + f"    case 2: {action}\n"
        "    default: state = 3u; break;\n"
        "    }\n"
        "}"
    )
    return replace_one(source, match.group(), indent(dispatch, indentation))


def change_control(source, sample, exception):
    if exception:
        body = dedent(f"""\
            struct BranchSignal {{}};
            try {{
                if ({sample.expression}) {{
                    throw BranchSignal{{}};
                }}
                return false;
            }} catch (const BranchSignal&) {{
                return true;
            }}""")
    else:
        body = dedent(f"""\
            const bool selected = ({sample.expression});
            const auto bit = static_cast<unsigned>(selected);
            if (((bit * (bit + 1u)) & 1u) != 0u) {{
                return !selected;
            }}
            return selected;""")
    return change_condition(source, sample, body)


def change_oop(source, sample, raii):
    if raii:
        body = dedent(f"""\
            struct DeferredFlag {{
                bool& destination;
                bool value;
                ~DeferredFlag() {{ destination = value; }}
            }};
            bool selected = false;
            {{
                const DeferredFlag pending{{selected, ({sample.expression})}};
            }}
            return selected;""")
    else:
        body = dedent(f"""\
            struct Decision {{
                bool value;
                bool operator+(Decision other) const {{ return value != other.value; }}
            }};
            return Decision{{({sample.expression})}} + Decision{{false}};""")
    return change_condition(source, sample, body)


def change_vm(source, sample, stack):
    second = " ".join(sample.second.split())
    if stack:
        bytecode = "11, 23, 29, 53" if sample.logic else "11, 53"
        shortcut = "true" if sample.logic == " || " else "false"
        binary_operations = (
            "    case 23:\n"
            f"        if (values.at(depth - 1) == {shortcut}) return values.at(depth - 1);\n"
            "        --depth;\n"
            "        break;\n"
            f"    case 29: values.at(depth++) = ({second}); break;\n"
        ) if sample.logic else ""
        body = (
            f"constexpr unsigned char program[] = {{{bytecode}}};\n"
            "std::array<bool, 1> values{};\n"
            "std::size_t depth = 0;\n"
            "for (const auto opcode : program) {\n"
            "    switch (opcode) {\n"
            f"    case 11: values.at(depth++) = ({sample.first}); break;\n"
            + binary_operations
            + "    case 53: return values.at(depth - 1);\n"
            "    default: return false;\n"
            "    }\n"
            "}\n"
            "return false;"
        )
        source = with_headers(source, "array", "cstddef")
    else:
        bytecode = "17, 41, 67, 89" if sample.logic else "17, 89"
        shortcut = "true" if sample.logic == " || " else "false"
        binary_operations = (
            f"    case 41: if (flag == {shortcut}) pc = 3; break;\n"
            f"    case 67: flag = ({second}); break;\n"
        ) if sample.logic else ""
        body = (
            f"constexpr unsigned char program[] = {{{bytecode}}};\n"
            "bool flag = false;\n"
            "for (std::size_t pc = 0; pc < sizeof(program);) {\n"
            "    switch (program[pc++]) {\n"
            f"    case 17: flag = ({sample.first}); break;\n"
            + binary_operations
            + "    case 89: return flag;\n"
            "    default: return false;\n"
            "    }\n"
            "}\n"
            "return false;"
        )
        source = with_headers(source, "cstddef")
    return change_condition(source, sample, body)


TRANSFORMS = {
    "SC-XOR": ("Che literal bằng XOR rồi khôi phục tại chỗ dùng.",
               lambda source, sample: mask_literal(source, sample, use_xor=True)),
    "SC-ADD": ("Che literal bằng độ dời cộng rồi trừ lại tại chỗ dùng.",
               lambda source, sample: mask_literal(source, sample, use_xor=False)),
    "MBA-CARRY": ("Trộn XOR, AND và phần nhớ của phép cộng.",
                  lambda source, sample: change_arithmetic(source, sample, carry=True)),
    "MBA-UNION": ("Dùng OR, AND và số học trên phần bit chung.",
                  lambda source, sample: change_arithmetic(source, sample, carry=False)),
    "CFF-SWITCH": ("Biểu diễn nhánh bằng trạng thái trong `while` + `switch`.", flatten_guard),
    "CFF-EXCEPTION": ("Chuyển kết quả nhánh qua ngoại lệ đánh dấu, được bắt tại chỗ.",
                      lambda source, sample: change_control(source, sample, exception=True)),
    "CFF-OPAQUE": ("Thêm nhánh bất khả thi dựa trên tích hai số nguyên liên tiếp.",
                   lambda source, sample: change_control(source, sample, exception=False)),
    "OOP-OPERATOR": ("Đặt quyết định trong `operator+` của một kiểu cục bộ.",
                     lambda source, sample: change_oop(source, sample, raii=False)),
    "OOP-RAII": ("Ghi kết quả điều kiện khi destructor của đối tượng cục bộ chạy.",
                 lambda source, sample: change_oop(source, sample, raii=True)),
    "VM-STACK": ("Diễn giải bytecode cố định với một ô stack cho điều kiện.",
                 lambda source, sample: change_vm(source, sample, stack=True)),
    "VM-ACC": ("Diễn giải bytecode cố định với accumulator và program counter.",
               lambda source, sample: change_vm(source, sample, stack=False)),
}


def artifacts():
    generated = {}
    for sample_id, sample in SAMPLES.items():
        sources = {role: (ROOT / role / f"{sample_id}.cpp").read_text(encoding="utf-8") for role in ROLES}
        notes = [f"# Biến thể source-level của {sample_id}", "",
                 f"Nguồn của cặp gồm [base](../../base/{sample_id}.cpp) và [fixed](../../fixed/{sample_id}.cpp).",
                 f"Điều kiện được chọn trong mẫu là `{sample.expression}`.",
                 f"Hai biến thể SC thay literal `{sample.literal!r}` tại `{sample.literal_site}`."]
        if sample_id == "S04":
            notes.append("Hai biến thể MBA thay phép cộng `reserved_ + units`, giữ kết quả theo `uint32_t`.")
        if sample_id == "S06":
            notes.append("`CFF-SWITCH` chuyển vòng duyệt bản tin thành các trạng thái kiểm tra cận, lọc, ghi và tăng chỉ số.")
        notes.extend(["", "| Biến thể | Cách áp dụng | Có điểm yếu mục tiêu | Đối chứng đã sửa |",
                      "| --- | --- | --- | --- |"])
        for variant, (description, transform) in TRANSFORMS.items():
            for role, source in sources.items():
                try:
                    result = transform(source, sample)
                except ValueError as error:
                    raise ValueError(f"{role}/{sample_id}/{variant}: {error}") from error
                if result == source:
                    raise ValueError(f"{role}/{sample_id}/{variant}: the source was not transformed")
                generated[Path(variant, role, f"{sample_id}.cpp")] = result
            notes.append(f"| `{variant}` | {description} | [C++][{variant}-base] | [C++][{variant}-fixed] |")
        notes.append("")
        for variant in TRANSFORMS:
            for role in ROLES:
                notes.append(f"[{variant}-{role}]: {variant}/{role}/{sample_id}.cpp")
        generated[Path(f"{sample_id}.md")] = "\n".join(notes) + "\n"
    return generated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare committed artifacts with regenerated bytes")
    args = parser.parse_args()
    expected = artifacts()
    expected_cpp = {path for path in expected if path.suffix == ".cpp"}
    extra = {path.relative_to(OUTPUT) for path in OUTPUT.rglob("*.cpp")} - expected_cpp
    if extra:
        parser.error(f"Unexpected C++ fixtures: {', '.join(map(str, sorted(extra)))}")
    changed = []
    for relative, content in expected.items():
        path = OUTPUT / relative
        data = content.encode("utf-8")
        if path.is_file() and path.read_bytes().replace(b"\r\n", b"\n") == data:
            continue
        if args.check:
            changed.append(relative.as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if changed:
        parser.error(f"Missing or stale artifacts: {', '.join(changed)}")
    digest = hashlib.sha256()
    for path in sorted(expected_cpp):
        digest.update(path.as_posix().encode("ascii") + b"\0" + expected[path].encode("utf-8") + b"\0")
    print(f"{len(expected_cpp)} C++ fixtures, {len(expected) - len(expected_cpp)} notes, SHA-256 {digest.hexdigest()}")


if __name__ == "__main__":
    main()
