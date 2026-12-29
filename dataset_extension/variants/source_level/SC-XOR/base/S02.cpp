#include <array>
#include <cstddef>
#include <string>
#include <string_view>

using namespace std;

struct NoticeFields {
    string_view team;
    string_view topic;
};

namespace {

string render_notice(string_view layout, const NoticeFields& fields) {
    string text;
    for (size_t cursor = 0; cursor < layout.size();) {
        const auto remaining = layout.substr(cursor);
        if (remaining.starts_with("{team}")) {
            text.append(fields.team);
            cursor += 6;
        } else if (remaining.starts_with("{topic}")) {
            text.append(fields.topic);
            cursor += 7;
        } else {
            text.push_back(layout[cursor]);
            ++cursor;
        }
    }
    return text;
}

}  // namespace

// A caller-supplied message is plain text for display.
string make_notice(string_view message,
                   const NoticeFields& public_fields,
                   bool compact) {
    if (message.empty()) {
        return render_notice([] {
            constexpr std::array<unsigned char, 15> code{0x26, 0x29, 0x38, 0x3c, 0x30, 0x20, 0x67, 0x7d, 0x26, 0x29, 0x32, 0x2d, 0x34, 0x3e, 0x20};
            std::array<char, 16> decoded{};
            for (std::size_t index = 0; index < code.size(); ++index) {
                decoded[index] = static_cast<char>(code[index] ^ 93u);
            }
            return decoded;
        }().data(), public_fields);
    }

    const NoticeFields compact_fields{public_fields.team, {}};
    return render_notice(message, compact ? compact_fields : public_fields);
}
